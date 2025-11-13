from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

# Global Settings
from django.conf import settings
settings.DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# User type choices
USER_TYPES = (
    ('seeker', 'Job Seeker'),
    ('employer', 'Employer'),
)

# Profile Model
class Profile(models.Model):
    """
    Extended user model for both job seekers and employers.
    Each user has a one-to-one profile that stores additional information.
    """

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    user_type = models.CharField(max_length=10, choices=USER_TYPES)

    # Employer-only fields
    company_name = models.CharField(max_length=200, blank=True)
    logo = models.ImageField(upload_to='logos/', blank=True, null=True)

    # Common fields
    phone = models.CharField(max_length=50, blank=True)
    location = models.CharField(max_length=200, blank=True)

    # Seeker-only fields
    skills = models.TextField(blank=True)
    education = models.TextField(blank=True)
    experience = models.TextField(blank=True)
    resume = models.FileField(upload_to='resumes/', blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} ({self.user_type})"

    class Meta:
        verbose_name = "Profile"
        verbose_name_plural = "Profiles"

# Job Model
class Job(models.Model):
    """
    Represents a job posting created by an employer.
    """

    employer = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,
        limit_choices_to={'user_type': 'employer'},
        related_name='jobs',
        help_text="The employer who posted this job."
    )
    title = models.CharField(max_length=255)
    description = models.TextField()
    location = models.CharField(max_length=200, blank=True)
    skills = models.CharField(max_length=255, blank=True)

    # Salary range
    salary_min = models.IntegerField(blank=True, null=True)
    salary_max = models.IntegerField(blank=True, null=True)

    # Job attributes
    JOB_TYPES = (
        ('full-time', 'Full-time'),
        ('part-time', 'Part-time'),
        ('remote', 'Remote'),
        ('contract', 'Contract'),
    )
    job_type = models.CharField(max_length=50, choices=JOB_TYPES, default='full-time')

    EXPERIENCE_LEVELS = (
        ('entry', 'Entry'),
        ('mid', 'Mid'),
        ('senior', 'Senior'),
    )
    experience_level = models.CharField(max_length=50, choices=EXPERIENCE_LEVELS, default='entry')

    # Dates
    deadline = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.title} ({self.employer.company_name or self.employer.user.username})"

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['title']),
            models.Index(fields=['location']),
            models.Index(fields=['job_type']),
        ]
        verbose_name = "Job"
        verbose_name_plural = "Jobs"

# Application Model
class Application(models.Model):
    """
    Represents an application made by a job seeker to a specific job.
    Employers can update its status.
    """

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    applicant = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,
        limit_choices_to={'user_type': 'seeker'},
        related_name='applications'
    )
    cover_letter = models.TextField(blank=True)
    cv = models.FileField(upload_to='applications/', blank=True, null=True)

    applied_at = models.DateTimeField(default=timezone.now)
    STATUS_CHOICES = (
        ('applied', 'Applied'),
        ('reviewed', 'Reviewed'),
        ('rejected', 'Rejected'),
        ('hired', 'Hired'),
    )
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='applied')

    def __str__(self):
        return f"{self.applicant.user.username} → {self.job.title}"

    class Meta:
        ordering = ['-applied_at']
        verbose_name = "Application"
        verbose_name_plural = "Applications"

# SavedJob Model
class SavedJob(models.Model):
    """
    Stores jobs saved by job seekers for later viewing.
    """

    seeker = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,
        limit_choices_to={'user_type': 'seeker'},
        related_name='saved_jobs'
    )
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='saved_by')
    saved_at = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ('seeker', 'job')
        ordering = ['-saved_at']
        verbose_name = "Saved Job"
        verbose_name_plural = "Saved Jobs"

    def __str__(self):
        return f"{self.seeker.user.username} saved {self.job.title}"
