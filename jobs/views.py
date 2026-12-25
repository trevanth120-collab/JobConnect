
import time
from django.http import HttpResponseRedirect
import cloudinary.uploader
import cloudinary.utils
from django.db.models import Count
from django.contrib import messages
from django.core.paginator import Paginator
from django.contrib.auth.models import Group
from functools import wraps
from django.core.exceptions import PermissionDenied
from django.core.mail import send_mail
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth import login, logout
from django.shortcuts import render, get_object_or_404, redirect
from .models import Job, Application, CandidateProfile, SavedJob
from .forms import ApplicationForm, CandidateProfileForm, JobForm
from django.http import FileResponse, Http404
from django.views.decorators.http import require_POST
from django.utils.http import url_has_allowed_host_and_scheme

def recruiter_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        if not request.user.groups.filter(name='Recruiters').exists():
            raise PermissionDenied

        return view_func(request, *args, **kwargs)

    return wrapper



def home(request):
    jobs = Job.objects.all().order_by('-id')

    title = request.GET.get('title', '')
    company = request.GET.get('company', '')
    location = request.GET.get('location', '')

    if title:
        jobs = jobs.filter(title__icontains=title)

    if company:
        jobs = jobs.filter(company__icontains=company)

    if location:
        jobs = jobs.filter(location__icontains=location)

    job_count = jobs.count()

    paginator = Paginator(jobs, 6)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    return render(request, 'jobs/home.html', {
        'jobs': page_obj,
        'page_obj': page_obj,
        'job_count': job_count,
        'title': title,
        'company': company,
        'location': location
    })



def job_detail(request, job_id):
    job = get_object_or_404(Job, id=job_id)

    return render(request, 'jobs/job_detail.html', {
        'job': job
    })



@login_required(login_url='login')
def apply_job(request, job_id):

    if not request.user.groups.filter(name='Candidates').exists():
        raise PermissionDenied

    job = get_object_or_404(Job, id=job_id)

    already_applied = Application.objects.filter(
        job=job,
        candidate=request.user
    ).exists()

    if already_applied:
        messages.warning(
            request,
            'You have already applied for this job.'
        )
        return render(request, 'jobs/already_applied.html', {
            'job': job
        })

    if request.method == 'POST':
        form = ApplicationForm(request.POST)

        if form.is_valid():
            application = form.save(commit=False)
            application.job = job
            application.candidate = request.user
            application.save()

            messages.success(
                request,
                'Your job application was submitted successfully!'
            )

            return redirect('home')

        else:
            messages.error(
                request,
                'Please correct the errors in the application form.'
            )

    else:
        form = ApplicationForm()

    return render(request, 'jobs/apply_job.html', {
        'form': form,
        'job': job
    })



@login_required(login_url='login')
def my_applications(request):

    if not request.user.groups.filter(name='Candidates').exists():
        raise PermissionDenied

    applications = Application.objects.filter(
        candidate=request.user
    )

    return render(request, 'jobs/my_applications.html', {
        'applications': applications
    })



def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()

            candidate_group, created = Group.objects.get_or_create(
                name='Candidates'
            )

            user.groups.add(candidate_group)

            login(request, user)
            return redirect('home')

    else:
        form = UserCreationForm()

    return render(request, 'jobs/register.html', {
        'form': form
    })




def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            next_url = request.POST.get('next') or request.GET.get('next')

            if next_url and url_has_allowed_host_and_scheme(
                url=next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure()
            ):
                return redirect(next_url)

            return redirect('home')

    else:
        form = AuthenticationForm()

    return render(request, 'jobs/login.html', {
        'form': form
    })



@login_required(login_url='login')
@require_POST
def user_logout(request):
    logout(request)
    return redirect('home')


@login_required(login_url='login')
def candidate_profile(request):
    profile, created = CandidateProfile.objects.get_or_create(
        user=request.user,
        defaults={
            'full_name': '',
            'phone': '',
            'skills': ''
        }
    )

    if request.method == 'POST':
        form = CandidateProfileForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if form.is_valid():
            uploaded_resume = request.FILES.get('resume')

            try:
                profile = form.save(commit=False)

                if uploaded_resume:
                    # Upload resume directly to Cloudinary
                    result = cloudinary.uploader.upload(
                        uploaded_resume,
                        resource_type='raw',
                        type='authenticated',
                        folder='jobconnect/resumes',
                        use_filename=True,
                        unique_filename=True
                    )

                    # Store Cloudinary public ID in the FileField column
                    profile.resume = result['public_id']

                profile.save()
                form.save_m2m()

                messages.success(
                    request,
                    'Profile updated successfully!'
                )

                return redirect('candidate_profile')

            except Exception:
                messages.error(
                    request,
                    'Profile update failed. Please try again.'
                )

    else:
        form = CandidateProfileForm(instance=profile)

    return render(request, 'jobs/candidate_profile.html', {
        'form': form
    })


@login_required(login_url='login')
def view_profile(request):
    profile = get_object_or_404(
        CandidateProfile,
        user=request.user
    )

    completed_fields = [
        bool(profile.full_name.strip()),
        bool(profile.phone.strip()),
        bool(profile.skills.strip()),
        bool(profile.resume)
    ]

    completion_percentage = int(
        (sum(completed_fields) / len(completed_fields)) * 100
    )

    return render(request, 'jobs/view_profile.html', {
        'profile': profile,
        'completion_percentage': completion_percentage
    })



@login_required(login_url='login')
@recruiter_required
def recruiter_dashboard(request):

    jobs = Job.objects.filter(
        posted_by=request.user
    )

    total_jobs = jobs.count()

    applications = Application.objects.filter(
        job__posted_by=request.user
    )

    total_applications = applications.count()

    pending_applications = applications.filter(
        status='Pending'
    ).count()

    shortlisted_applications = applications.filter(
        status='Shortlisted'
    ).count()

    rejected_applications = applications.filter(
        status='Rejected'
    ).count()

    selected_applications = applications.filter(
        status='Selected'
    ).count()

    return render(
        request,
        'jobs/recruiter_dashboard.html',
        {
            'jobs': jobs,
            'total_jobs': total_jobs,
            'total_applications': total_applications,
            'pending_applications': pending_applications,
            'shortlisted_applications': shortlisted_applications,
            'rejected_applications': rejected_applications,
            'selected_applications': selected_applications,
        }
    )


@login_required(login_url='login')
@recruiter_required
def add_job(request):

    if request.method == 'POST':
        form = JobForm(request.POST)

        if form.is_valid():
            job = form.save(commit=False)
            job.posted_by = request.user
            job.save()

            messages.success(
            request,
            'Job posted successfully!'
)

        return redirect('recruiter_dashboard')
    else:
        form = JobForm()

    return render(request, 'jobs/add_job.html', {'form': form})




@login_required(login_url='login')
@recruiter_required
def edit_job(request, job_id):

    job = get_object_or_404(
        Job,
        id=job_id,
        posted_by=request.user
    )

    if request.method == 'POST':
        form = JobForm(request.POST, instance=job)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Job updated successfully!'
            )

            return redirect('recruiter_dashboard')

    else:
        form = JobForm(instance=job)

    return render(request, 'jobs/edit_job.html', {
        'form': form,
        'job': job
    })





@login_required(login_url='login')
@recruiter_required
def delete_job(request, job_id):

    job = get_object_or_404(
        Job,
        id=job_id,
        posted_by=request.user
    )

    if request.method == 'POST':
        job.delete()

        messages.success(
            request,
            'Job deleted successfully!'
        )

        return redirect('recruiter_dashboard')

    return render(request, 'jobs/delete_job.html', {
        'job': job
    })





@login_required(login_url='login')
@recruiter_required
def view_applicants(request, job_id):

    job = get_object_or_404(
        Job,
        id=job_id,
        posted_by=request.user
    )

    applications = Application.objects.filter(
        job=job
    ).select_related(
        'candidate',
        'candidate__candidateprofile'
    )

    # Status filter
    selected_status = request.GET.get('status', '')

    valid_statuses = [
        'Pending',
        'Shortlisted',
        'Rejected',
        'Selected'
    ]

    if selected_status in valid_statuses:
        applications = applications.filter(
            status=selected_status
        )
    else:
        selected_status = ''

    # Candidate search
    from django.db.models import Q

    search_query = request.GET.get('search', '').strip()

    if search_query:
        applications = applications.filter(
            Q(candidate_name__icontains=search_query) |
            Q(candidate_email__icontains=search_query) |
            Q(candidate__candidateprofile__skills__icontains=search_query)
        )

    return render(
        request,
        'jobs/view_applicants.html',
        {
            'job': job,
            'applications': applications,
            'selected_status': selected_status,
            'valid_statuses': valid_statuses,
            'search_query': search_query
        }
    )



import logging
import os
from django.http import FileResponse, Http404, HttpResponseServerError

logger = logging.getLogger(__name__)


@login_required(login_url='login')
@recruiter_required
def download_resume(request, application_id):
    try:
        application = get_object_or_404(
            Application,
            id=application_id,
            job__posted_by=request.user
        )

        profile = get_object_or_404(
            CandidateProfile,
            user=application.candidate
        )

        if not profile.resume:
            raise Http404("Resume not found")

        # Get the Cloudinary public ID
        public_id = profile.resume.name

        # Extract the PDF format from the raw asset identifier
        file_format = os.path.splitext(public_id)[1].lstrip('.')

        if not file_format:
            raise Http404("Resume format not found")

        # Generate a temporary download URL (5 minutes)
        expires_at = int(time.time()) + 300

        download_url = cloudinary.utils.private_download_url(
            public_id,
            file_format,
            resource_type='raw',
            type='authenticated',
            expires_at=expires_at,
            attachment=True
        )

        return HttpResponseRedirect(download_url)

    except Http404:
        raise

    except Exception:
        logger.exception("Resume download failed")
        return HttpResponseServerError(
            "Resume download failed. Check server logs."
        )


@login_required(login_url='login')
@recruiter_required
@require_POST
def update_application_status(request, application_id):

    application = get_object_or_404(
        Application,
        id=application_id,
        job__posted_by=request.user
    )

    new_status = request.POST.get('status')

    valid_statuses = [
        'Pending',
        'Shortlisted',
        'Rejected',
        'Selected'
    ]

    if new_status not in valid_statuses:

        messages.error(
            request,
            'Invalid application status.'
        )

        return redirect(
            'view_applicants',
            job_id=application.job.id
        )

    old_status = application.status

    if old_status == new_status:

        messages.info(
            request,
            'Application status is already set to this value.'
        )

        return redirect(
            'view_applicants',
            job_id=application.job.id
        )

    application.status = new_status
    application.save()

    send_mail(
        subject=f'Job Application Update - {application.job.title}',

        message=f'''
Hello {application.candidate_name},

Your application status for {application.job.title}
at {application.job.company} has been updated.

Previous Status: {old_status}
New Status: {new_status}

Thank you for using JobConnect.
''',

        from_email=None,
        recipient_list=[application.candidate_email],
        fail_silently=False,
    )

    messages.success(
        request,
        f'Application status updated to {new_status}. Email notification sent.'
    )

    return redirect(
        'view_applicants',
        job_id=application.job.id
    )


@login_required(login_url='login')
@require_POST
def save_job(request, job_id):

    if not request.user.groups.filter(name='Candidates').exists():
        messages.error(request, 'Only candidates can access saved jobs.')
        return redirect('home')

    job = get_object_or_404(Job, id=job_id)

    saved_job, created = SavedJob.objects.get_or_create(
        user=request.user,
        job=job
    )

    if created:
        messages.success(request, 'Job saved successfully!')
    else:
        messages.info(request, 'You have already saved this job.')

    return redirect('home')


@login_required(login_url='login')
def saved_jobs(request):

    if not request.user.groups.filter(name='Candidates').exists():
        messages.error(request, 'Only candidates can access saved jobs.')
        return redirect('home')

    saved_jobs = SavedJob.objects.filter(
        user=request.user
    ).select_related('job').order_by('-saved_at')

    return render(request, 'jobs/saved_jobs.html', {
        'saved_jobs': saved_jobs
    })


@login_required(login_url='login')
@require_POST
def remove_saved_job(request, job_id):

    if not request.user.groups.filter(name='Candidates').exists():
        messages.error(request, 'Only candidates can access saved jobs.')
        return redirect('home')

    saved_job = get_object_or_404(
        SavedJob,
        user=request.user,
        job_id=job_id
    )

    saved_job.delete()

    messages.success(
        request,
        'Job removed from your saved jobs.'
    )

    return redirect('saved_jobs')
