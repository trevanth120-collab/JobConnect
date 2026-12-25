from django.db import models
from django.conf import settings

class Job(models.Model):

    title = models.CharField(max_length=100)

    company = models.CharField(max_length=100)

    salary = models.CharField(max_length=50)

    location = models.CharField(max_length=100)

    posted_by = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.CASCADE,
    related_name='posted_jobs'
)

    def __str__(self):
        return self.title

class Application(models.Model):
    job = models.ForeignKey(Job, on_delete=models.CASCADE)


    candidate = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.CASCADE,
    related_name='applications'
)


    candidate_name = models.CharField(max_length=100)
    candidate_email = models.EmailField()
    applied_at = models.DateTimeField(auto_now_add=True)
    STATUS_CHOICES = [
    ('Pending', 'Pending'),
    ('Shortlisted', 'Shortlisted'),
    ('Rejected', 'Rejected'),
    ('Selected', 'Selected'),
    ]

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    def __str__(self):
        return self.candidate_name

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['job', 'candidate'],
                name='unique_candidate_job_application'
            )
        ]


class CandidateProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    skills = models.TextField(blank=True)

    resume = models.FileField(
        upload_to='resumes/',
        blank=True,
        null=True,
        max_length=255
    )

    def __str__(self):
        return self.user.username


class SavedJob(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='saved_jobs'
    )

    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name='saved_by_users'
    )

    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'job'],
                name='unique_saved_job_per_user'
            )
        ]

    def __str__(self):
        return f"{self.user.username} - {self.job.title}"
