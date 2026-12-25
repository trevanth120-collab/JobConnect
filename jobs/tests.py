
from django.contrib.auth.models import User, Group
from django.test import TestCase
from django.urls import reverse
from .models import Job, Application


class HomePageTest(TestCase):

    # Test 1: Homepage loads successfully
    def test_homepage_loads(self):
        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Find Your Dream Job')

    # Test 2: Job appears on homepage
    def test_job_appears_on_homepage(self):
        recruiter = User.objects.create_user(
            username='homepage_recruiter',
            password='TestPass123!'
        )

        Job.objects.create(
            title='Python Developer',
            company='Tech Solutions',
            salary='6 LPA',
            location='Hyderabad',
            posted_by=recruiter
        )

        response = self.client.get(reverse('home'))

        self.assertContains(response, 'Python Developer')
        self.assertContains(response, 'Tech Solutions')

    # Test 3: Candidate registration
    def test_candidate_registration(self):
        response = self.client.post(
            reverse('register'),
            {
                'username': 'testcandidate',
                'password1': 'StrongTestPass123!',
                'password2': 'StrongTestPass123!'
            }
        )

        user = User.objects.get(username='testcandidate')

        self.assertIsNotNone(user)

        self.assertTrue(
            user.groups.filter(name='Candidates').exists()
        )

        self.assertRedirects(response, reverse('home'))

        self.assertTrue(response.wsgi_request.user.is_authenticated)

    # Test 4: Prevent duplicate job applications
    def test_duplicate_job_application(self):
        recruiter = User.objects.create_user(
            username='duplicate_job_recruiter',
            password='TestPass123!'
        )

        user = User.objects.create_user(
            username='candidate1',
            password='TestPass123!'
        )

        candidates_group, created = Group.objects.get_or_create(
            name='Candidates'
        )
        user.groups.add(candidates_group)

        job = Job.objects.create(
            title='Python Developer',
            company='Tech Solutions',
            salary='6 LPA',
            location='Hyderabad',
            posted_by=recruiter
        )

        Application.objects.create(
            job=job,
            candidate=user,
            candidate_name='Test Candidate',
            candidate_email='candidate@gmail.com'
        )

        self.client.force_login(user)

        response = self.client.get(
            reverse('apply_job', args=[job.id])
        )

        self.assertEqual(response.status_code, 200)

        self.assertTemplateUsed(
            response,
            'jobs/already_applied.html'
        )

        self.assertEqual(
            Application.objects.filter(
                job=job,
                candidate=user
            ).count(),
            1
        )

    # Test 5: Candidate cannot access recruiter dashboard
    def test_candidate_cannot_access_recruiter_dashboard(self):
        user = User.objects.create_user(
            username='normalcandidate',
            password='TestPass123!'
        )

        self.client.force_login(user)

        response = self.client.get(
            reverse('recruiter_dashboard')
        )

        self.assertEqual(response.status_code, 403)

    # Test 6: Recruiter sees only their own jobs
    def test_recruiter_sees_only_own_jobs(self):
        recruiter_group, created = Group.objects.get_or_create(
            name='Recruiters'
        )

        recruiter1 = User.objects.create_user(
            username='recruiter1',
            password='TestPass123!'
        )

        recruiter2 = User.objects.create_user(
            username='recruiter2',
            password='TestPass123!'
        )

        recruiter1.groups.add(recruiter_group)
        recruiter2.groups.add(recruiter_group)

        Job.objects.create(
            title='Python Developer',
            company='Company A',
            salary='6 LPA',
            location='Hyderabad',
            posted_by=recruiter1
        )

        Job.objects.create(
            title='Java Developer',
            company='Company B',
            salary='7 LPA',
            location='Hyderabad',
            posted_by=recruiter2
        )

        self.client.force_login(recruiter1)

        response = self.client.get(
            reverse('recruiter_dashboard')
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Python Developer')
        self.assertNotContains(response, 'Java Developer')

    # Test 7: Recruiter can post a job
    def test_recruiter_can_post_job(self):
        recruiter_group, created = Group.objects.get_or_create(
            name='Recruiters'
        )

        recruiter = User.objects.create_user(
            username='recruiter3',
            password='TestPass123!'
        )

        recruiter.groups.add(recruiter_group)

        self.client.force_login(recruiter)

        response = self.client.post(
            reverse('add_job'),
            {
                'title': 'Django Developer',
                'company': 'ABC Technologies',
                'salary': '8 LPA',
                'location': 'Hyderabad'
            }
        )

        self.assertRedirects(
            response,
            reverse('recruiter_dashboard')
        )

        job = Job.objects.get(title='Django Developer')

        self.assertEqual(job.posted_by, recruiter)

    # Test 8: Recruiter can edit their own job
    def test_recruiter_can_edit_own_job(self):
        recruiter_group, created = Group.objects.get_or_create(
            name='Recruiters'
        )

        recruiter = User.objects.create_user(
            username='recruiter4',
            password='TestPass123!'
        )

        recruiter.groups.add(recruiter_group)

        job = Job.objects.create(
            title='Python Developer',
            company='Old Company',
            salary='5 LPA',
            location='Hyderabad',
            posted_by=recruiter
        )

        self.client.force_login(recruiter)

        response = self.client.post(
            reverse('edit_job', args=[job.id]),
            {
                'title': 'Senior Python Developer',
                'company': 'New Company',
                'salary': '10 LPA',
                'location': 'Bangalore'
            }
        )

        self.assertRedirects(
            response,
            reverse('recruiter_dashboard')
        )

        job.refresh_from_db()

        self.assertEqual(job.title, 'Senior Python Developer')
        self.assertEqual(job.company, 'New Company')
        self.assertEqual(job.salary, '10 LPA')
        self.assertEqual(job.location, 'Bangalore')
        self.assertEqual(job.posted_by, recruiter)

    # Test 9: Recruiter cannot edit another recruiter's job
    def test_recruiter_cannot_edit_other_recruiters_job(self):
        recruiter_group, created = Group.objects.get_or_create(
            name='Recruiters'
        )

        recruiter_a = User.objects.create_user(
            username='recruiter_a',
            password='TestPass123!'
        )

        recruiter_b = User.objects.create_user(
            username='recruiter_b',
            password='TestPass123!'
        )

        recruiter_a.groups.add(recruiter_group)
        recruiter_b.groups.add(recruiter_group)

        job = Job.objects.create(
            title='Java Developer',
            company='Company B',
            salary='7 LPA',
            location='Hyderabad',
            posted_by=recruiter_b
        )

        self.client.force_login(recruiter_a)

        response = self.client.post(
            reverse('edit_job', args=[job.id]),
            {
                'title': 'Hacked Job',
                'company': 'Fake Company',
                'salary': '1 LPA',
                'location': 'Delhi'
            }
        )

        self.assertEqual(response.status_code, 404)

        job.refresh_from_db()

        self.assertEqual(job.title, 'Java Developer')
        self.assertEqual(job.company, 'Company B')
        self.assertEqual(job.posted_by, recruiter_b)

    # Test 10: Recruiter can delete their own job
    def test_recruiter_can_delete_own_job(self):
        recruiter_group, created = Group.objects.get_or_create(
            name='Recruiters'
        )

        recruiter = User.objects.create_user(
            username='recruiter5',
            password='TestPass123!'
        )

        recruiter.groups.add(recruiter_group)

        job = Job.objects.create(
            title='Frontend Developer',
            company='Tech Company',
            salary='6 LPA',
            location='Hyderabad',
            posted_by=recruiter
        )

        self.client.force_login(recruiter)

        response = self.client.post(
            reverse('delete_job', args=[job.id])
        )

        self.assertRedirects(
            response,
            reverse('recruiter_dashboard')
        )

        self.assertFalse(
            Job.objects.filter(id=job.id).exists()
        )

    # Test 11: Recruiter cannot delete another recruiter's job
    def test_recruiter_cannot_delete_other_recruiters_job(self):
        recruiter_group, created = Group.objects.get_or_create(
            name='Recruiters'
        )

        recruiter_a = User.objects.create_user(
            username='recruiter_delete_a',
            password='TestPass123!'
        )

        recruiter_b = User.objects.create_user(
            username='recruiter_delete_b',
            password='TestPass123!'
        )

        recruiter_a.groups.add(recruiter_group)
        recruiter_b.groups.add(recruiter_group)

        job = Job.objects.create(
            title='Backend Developer',
            company='Company B',
            salary='8 LPA',
            location='Hyderabad',
            posted_by=recruiter_b
        )

        self.client.force_login(recruiter_a)

        response = self.client.post(
            reverse('delete_job', args=[job.id])
        )

        self.assertEqual(response.status_code, 404)

        self.assertTrue(
            Job.objects.filter(id=job.id).exists()
        )

        job.refresh_from_db()

        self.assertEqual(job.posted_by, recruiter_b)

    # Test 12: Candidate sees only their own applications
    def test_candidate_sees_only_own_applications(self):
        recruiter = User.objects.create_user(
            username='applications_recruiter',
            password='TestPass123!'
        )

        candidate1 = User.objects.create_user(
            username='candidate_a',
            password='TestPass123!'
        )

        candidate2 = User.objects.create_user(
            username='candidate_b',
            password='TestPass123!'
        )

        candidates_group, created = Group.objects.get_or_create(
            name='Candidates'
        )

        candidate1.groups.add(candidates_group)
        candidate2.groups.add(candidates_group)

        job1 = Job.objects.create(
            title='Python Developer',
            company='Tech Company A',
            salary='6 LPA',
            location='Hyderabad',
            posted_by=recruiter
        )

        job2 = Job.objects.create(
            title='Java Developer',
            company='Tech Company B',
            salary='7 LPA',
            location='Bangalore',
            posted_by=recruiter
        )

        Application.objects.create(
            job=job1,
            candidate=candidate1,
            candidate_name='Candidate A',
            candidate_email='candidate_a@gmail.com'
        )

        Application.objects.create(
            job=job2,
            candidate=candidate2,
            candidate_name='Candidate B',
            candidate_email='candidate_b@gmail.com'
        )

        self.client.force_login(candidate1)

        response = self.client.get(
            reverse('my_applications')
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Python Developer')
        self.assertNotContains(response, 'Java Developer')
