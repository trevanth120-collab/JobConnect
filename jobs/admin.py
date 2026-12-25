from django.contrib import admin
from .models import Job, Application, CandidateProfile, SavedJob


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'salary', 'location')


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = (
        'candidate_name',
        'candidate_email',
        'job',
        'applied_at'
    )

    search_fields = (
        'candidate_name',
        'candidate_email',
        'job__title'
    )

    list_filter = ('applied_at', 'job')

@admin.register(CandidateProfile)
class CandidateProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'full_name', 'phone')
    search_fields = ('user__username', 'full_name', 'phone')


@admin.register(SavedJob)
class SavedJobAdmin(admin.ModelAdmin):
    list_display = ('user', 'job', 'saved_at')
    search_fields = ('user__username', 'job__title')
    list_filter = ('saved_at',)