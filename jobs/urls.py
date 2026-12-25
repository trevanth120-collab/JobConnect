from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('job/<int:job_id>/', views.job_detail, name='job_detail'),
    path('job/<int:job_id>/apply/', views.apply_job, name='apply_job'),
    path('job/<int:job_id>/save/', views.save_job, name='save_job'),
    path('saved-jobs/', views.saved_jobs, name='saved_jobs'),
    path('saved-jobs/<int:job_id>/remove/',views.remove_saved_job,name='remove_saved_job'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('my-applications/', views.my_applications, name='my_applications'),
    path('profile/', views.candidate_profile, name='candidate_profile'),
    path('view-profile/', views.view_profile, name='view_profile'),

    path('recruiter-dashboard/', views.recruiter_dashboard, name='recruiter_dashboard'),
    path('add-job/', views.add_job, name='add_job'),

    path(
    'edit-job/<int:job_id>/',
    views.edit_job,
    name='edit_job'
),

path(
    'delete-job/<int:job_id>/',
    views.delete_job,
    name='delete_job'
),

    path(
        'recruiter/job/<int:job_id>/applicants/',
        views.view_applicants,
        name='view_applicants'
    ),

    path(
        'application/<int:application_id>/resume/',
        views.download_resume,
        name='download_resume'
    ),

    path(
        'application/<int:application_id>/update-status/',
        views.update_application_status,
        name='update_application_status'
    ),

    path(
        'password-reset/',
        auth_views.PasswordResetView.as_view(
            template_name='jobs/password_reset.html',
            email_template_name='jobs/password_reset_email.html',
            subject_template_name='jobs/password_reset_subject.txt',
        ),
        name='password_reset',
    ),

    path(
        'password-reset/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='jobs/password_reset_done.html'
        ),
        name='password_reset_done'
    ),

    path(
        'reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='jobs/password_reset_confirm.html'
        ),
        name='password_reset_confirm'
    ),

    path(
        'reset/done/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='jobs/password_reset_complete.html'
        ),
        name='password_reset_complete'
    ),
]