from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Public Pages
    path('', views.home, name='home'),  # Homepage showing latest jobs
    path('jobs/', views.job_list, name='job_list'),  # All job listings
    path('jobs/<int:job_id>/', views.job_detail, name='job_detail'),  # Job detail view
    # Authentication (Custom)
    path('register/seeker/', views.register_seeker, name='register_seeker'),  # Job seeker registration
    path('register/employer/', views.register_employer, name='register_employer'),  # Employer registration
    path('login/', views.user_login, name='login'),  # Login view
    path('logout/', views.user_logout, name='logout'),  # Logout user
    # User Profile
    path('profile/', views.profile, name='profile'),  # View/update profile info
    # Job Management (Employers)
    path('jobs/post/', views.post_job, name='post_job'),  # Post new job
    path('jobs/<int:job_id>/edit/', views.edit_job, name='edit_job'),  # Edit existing job
    path('jobs/<int:job_id>/delete/', views.delete_job, name='delete_job'),  # Delete job posting
    path('jobs/<int:job_id>/applicants/', views.applicants_list, name='applicants_list'),  # View applicants for a job
    # Applications & Saved Jobs (Seekers)
    path('jobs/<int:job_id>/apply/', views.apply_job, name='apply_job'),  # Apply to a job
    path('jobs/<int:job_id>/save/', views.toggle_save_job, name='toggle_save_job'),  # Save or unsave a job
    path('saved/', views.saved_jobs, name='saved_jobs'),  # View saved jobs
    # Dashboards
    path('dashboard/seeker/', views.seeker_dashboard, name='seeker_dashboard'),  # Seeker dashboard (applied & saved)
    path('dashboard/employer/', views.employer_dashboard, name='employer_dashboard'),  # Employer dashboard (posted jobs)
]
