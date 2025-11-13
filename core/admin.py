from django.contrib import admin
from .models import Profile, Job, Application, SavedJob

# Profile Admin
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'user_type', 'company_name', 'phone', 'location')
    list_filter = ('user_type',)
    search_fields = ('user__username', 'company_name', 'phone', 'location')
    ordering = ('user__username',)

# Job Admin
class ApplicationInline(admin.TabularInline):
    """Inline display of applications under each job."""
    model = Application
    extra = 0
    readonly_fields = ('applicant', 'applied_at', 'status')
    can_delete = False
@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'employer', 'location', 'job_type', 'experience_level', 'created_at', 'deadline')
    list_filter = ('job_type', 'experience_level', 'location', 'created_at')
    search_fields = ('title', 'description', 'skills', 'employer__company_name', 'location')
    ordering = ('-created_at',)
    inlines = [ApplicationInline]

# Application Admin
@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('job', 'applicant', 'status', 'applied_at')
    list_filter = ('status', 'applied_at')
    search_fields = ('job__title', 'applicant__user__username', 'cover_letter')
    readonly_fields = ('applied_at',)
    ordering = ('-applied_at',)

# SavedJob Admin (optional)
@admin.register(SavedJob)
class SavedJobAdmin(admin.ModelAdmin):
    list_display = ('seeker', 'job', 'saved_at')
    search_fields = ('seeker__user__username', 'job__title')
    ordering = ('-saved_at',)
