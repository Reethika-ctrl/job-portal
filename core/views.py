from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q
from django.db import IntegrityError
from django.core.paginator import Paginator
from django.contrib import messages
from .models import Profile, Job, Application, SavedJob

# HOME VIEW
def home(request):
    """Show the 6 latest job postings on the homepage."""
    latest_jobs = Job.objects.order_by('-created_at')[:6]
    return render(request, 'home.html', {'latest': latest_jobs})

# USER REGISTRATION (GENERIC)
def register_user(request, user_type):
    """
    Basic generic registration (not recommended for production).
    Uses separate register_seeker / register_employer for proper validation.
    """
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        company_name = request.POST.get('company_name', '')

        user = User.objects.create_user(username=username, email=email, password=password)
        Profile.objects.create(user=user, user_type=user_type, company_name=company_name)
        login(request, user)
        return redirect('profile')

    return render(request, 'register.html', {'user_type': user_type})

# JOB SEEKER REGISTRATION
def register_seeker(request):
    """Handles registration for job seekers with validation and duplicate checks."""
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()

        # Validate basic inputs
        if not username or not password:
            messages.error(request, "Username and password are required.")
            return redirect('register_seeker')

        # Check for duplicates
        if User.objects.filter(username=username).exists():
            messages.error(request, "That username is already taken.")
            return redirect('register_seeker')
        if email and User.objects.filter(email=email).exists():
            messages.error(request, "That email is already registered.")
            return redirect('register_seeker')

        # Create user & profile
        try:
            user = User.objects.create_user(username=username, email=email, password=password)
            Profile.objects.create(user=user, user_type='seeker')
            messages.success(request, "Account created successfully! Please log in.")
            return redirect('login')
        except IntegrityError:
            messages.error(request, "Something went wrong. Please try again.")
            return redirect('register_seeker')

    return render(request, 'auth/register_seeker.html')

# EMPLOYER REGISTRATION
def register_employer(request):
    """Handles registration for employers, including company name & location."""
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()
        company = request.POST.get('company', '').strip()
        location = request.POST.get('location', '').strip()

        # Validate required fields
        if not username or not password or not company:
            messages.error(request, "Username, password, and company name are required.")
            return redirect('register_employer')

        # Duplicate checks
        if User.objects.filter(username=username).exists():
            messages.error(request, "That username is already taken.")
            return redirect('register_employer')
        if email and User.objects.filter(email=email).exists():
            messages.error(request, "That email is already registered.")
            return redirect('register_employer')

        # Create user & profile
        try:
            user = User.objects.create_user(username=username, email=email, password=password)
            Profile.objects.create(user=user, user_type='employer',
                                   company_name=company, location=location)
            messages.success(request, "Employer account created! Please log in.")
            return redirect('login')
        except IntegrityError:
            messages.error(request, "An unexpected error occurred. Try again.")
            return redirect('register_employer')

    return render(request, 'auth/register_employer.html')

# LOGIN / 
def user_login(request):
    """Handles user login for both seekers and employers."""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        messages.error(request, "Invalid username or password.")

    return render(request, 'login.html')

# LOGOUT
def user_logout(request):
    """Logs out the user."""
    logout(request)
    return redirect('home')

# PROFILE VIEW / EDIT
@login_required
def profile(request):
    """Profile view and manual edit handler (no forms.py used)."""
    profile = Profile.objects.get(user=request.user)

    if request.method == 'POST':
        # Manual update from POST
        profile.phone = request.POST.get('phone', '')
        profile.location = request.POST.get('location', '')
        profile.skills = request.POST.get('skills', '')
        profile.education = request.POST.get('education', '')
        profile.experience = request.POST.get('experience', '')
        profile.company_name = request.POST.get('company_name', '')

        # File uploads
        if request.FILES.get('logo'):
            profile.logo = request.FILES.get('logo')
        if request.FILES.get('resume'):
            profile.resume = request.FILES.get('resume')

        profile.save()
        messages.success(request, "Profile updated successfully!")
        return redirect('profile')

    return render(request, 'profile.html', {'profile': profile})

# JOB LISTING + FILTERS + PAGINATION
def job_list(request):
    """Display all jobs with search, filters, and pagination."""
    qs = Job.objects.all().order_by('-created_at')

    # Extract filters
    q = request.GET.get('q', '').strip()
    location = request.GET.get('location', '').strip()
    skill = request.GET.get('skill', '').strip()
    job_type = request.GET.get('job_type', '').strip()
    exp = request.GET.get('experience', '').strip()
    salary_min = request.GET.get('salary_min', '').strip()
    salary_max = request.GET.get('salary_max', '').strip()

    # Combine filters
    filters = Q()
    if q:
        filters &= Q(title__icontains=q) | Q(description__icontains=q) | Q(employer__company_name__icontains=q)
    if location:
        filters &= Q(location__icontains=location)
    if skill:
        filters &= Q(skills__icontains=skill)
    if job_type:
        filters &= Q(job_type__iexact=job_type)
    if exp:
        filters &= Q(experience_level__iexact=exp)
    if salary_min.isdigit():
        filters &= Q(salary_max__gte=int(salary_min))
    if salary_max.isdigit():
        filters &= Q(salary_min__lte=int(salary_max))

    # Apply filters
    qs = qs.filter(filters).distinct()

    # Paginate results
    paginator = Paginator(qs, 6)
    page_number = request.GET.get('page')
    jobs_page = paginator.get_page(page_number)

    return render(request, 'jobs/list.html', {
        'jobs': jobs_page,
        'filters': request.GET,
        'total_jobs': qs.count(),
    })

# POST NEW JOB
@login_required
def post_job(request):
    """Employers can post a new job."""
    profile = Profile.objects.get(user=request.user)
    if profile.user_type != 'employer':
        return redirect('home')

    if request.method == 'POST':
        job = Job.objects.create(
            employer=profile,
            title=request.POST.get('title'),
            description=request.POST.get('description'),
            location=request.POST.get('location'),
            skills=request.POST.get('skills'),
            salary_min=request.POST.get('salary_min') or None,
            salary_max=request.POST.get('salary_max') or None,
            job_type=request.POST.get('job_type'),
            experience_level=request.POST.get('experience_level'),
            deadline=request.POST.get('deadline') or None,
        )
        messages.success(request, "Job posted successfully!")
        return redirect('job_detail', job_id=job.id)

    return render(request, 'jobs/post.html')

# JOB DETAIL VIEW
def job_detail(request, job_id):
    """Show a single job, with save/apply buttons and applicants (for employer)."""
    job = get_object_or_404(Job, id=job_id)
    applicants = None
    saved = False

    if request.user.is_authenticated:
        profile = Profile.objects.get(user=request.user)
        # Employer sees applicants
        if profile.user_type == 'employer' and profile.id == job.employer.id:
            applicants = job.applications.select_related('applicant')
        # Seeker sees save status
        if profile.user_type == 'seeker':
            saved = SavedJob.objects.filter(seeker=profile, job=job).exists()

    return render(request, 'jobs/detail.html', {
        'job': job,
        'applicants': applicants,
        'saved': saved,
    })

# APPLY FOR A JOB
@login_required
def apply_job(request, job_id):
    """Job seeker applies to a job (can upload CV or use stored resume)."""
    profile = Profile.objects.get(user=request.user)
    if profile.user_type != 'seeker':
        return redirect('home')

    job = get_object_or_404(Job, id=job_id)

    if request.method == 'POST':
        Application.objects.create(
            job=job,
            applicant=profile,
            cover_letter=request.POST.get('cover_letter', ''),
            cv=request.FILES.get('cv') or profile.resume
        )
        messages.success(request, "You have successfully applied for this job!")
        return redirect('seeker_dashboard')

    return render(request, 'jobs/apply.html', {'job': job})

# SEEKER DASHBOARD
@login_required
def seeker_dashboard(request):
    """Shows applied and saved jobs for seekers."""
    profile = Profile.objects.get(user=request.user)
    applied = Application.objects.filter(applicant=profile).order_by('-applied_at')
    saved_objs = SavedJob.objects.filter(seeker=profile).select_related('job').order_by('-saved_at')
    saved = [s.job for s in saved_objs]

    return render(request, 'dashboards/seeker.html', {
        'applied': applied,
        'saved': saved,
    })

# EMPLOYER DASHBOARD
@login_required
def employer_dashboard(request):
    """Displays all jobs posted by the employer."""
    profile = Profile.objects.get(user=request.user)
    if profile.user_type != 'employer':
        return redirect('home')

    posted = Job.objects.filter(employer=profile).order_by('-created_at')
    return render(request, 'dashboards/employer.html', {'posted': posted})

# EDIT JOB
@login_required
def edit_job(request, job_id):
    """Allows employer to edit their own job posting."""
    profile = Profile.objects.get(user=request.user)
    job = get_object_or_404(Job, id=job_id)

    # Only the job owner can edit
    if profile.user_type != 'employer' or job.employer.id != profile.id:
        return redirect('home')

    if request.method == 'POST':
        job.title = request.POST.get('title')
        job.description = request.POST.get('description')
        job.location = request.POST.get('location')
        job.skills = request.POST.get('skills')
        job.salary_min = request.POST.get('salary_min') or None
        job.salary_max = request.POST.get('salary_max') or None
        job.job_type = request.POST.get('job_type')
        job.experience_level = request.POST.get('experience_level')
        job.deadline = request.POST.get('deadline') or None
        job.save()
        messages.success(request, "Job updated successfully!")
        return redirect('job_detail', job_id=job.id)

    return render(request, 'jobs/edit.html', {'job': job})

# DELETE JOB
@login_required
def delete_job(request, job_id):
    """Allows employer to delete their own job."""
    profile = Profile.objects.get(user=request.user)
    job = get_object_or_404(Job, id=job_id)

    if profile.user_type != 'employer' or job.employer.id != profile.id:
        return redirect('home')

    if request.method == 'POST':
        job.delete()
        messages.success(request, "Job deleted successfully!")
        return redirect('employer_dashboard')

    return render(request, 'jobs/delete_confirm.html', {'job': job})

# SAVE / UNSAVE JOB
@login_required
def toggle_save_job(request, job_id):
    """Toggle job saved/unsaved for job seekers."""
    profile = Profile.objects.get(user=request.user)
    if profile.user_type != 'seeker':
        return redirect('home')

    job = get_object_or_404(Job, id=job_id)
    saved = SavedJob.objects.filter(seeker=profile, job=job)

    if saved.exists():
        saved.delete()
        messages.info(request, "Job removed from saved list.")
    else:
        SavedJob.objects.create(seeker=profile, job=job)
        messages.success(request, "Job saved successfully!")

    return redirect('job_detail', job_id=job.id)

# VIEW SAVED JOBS
@login_required
def saved_jobs(request):
    """Displays all jobs saved by the seeker."""
    profile = Profile.objects.get(user=request.user)
    if profile.user_type != 'seeker':
        return redirect('home')

    saved_objs = SavedJob.objects.filter(seeker=profile).select_related('job').order_by('-saved_at')
    return render(request, 'jobs/saved_list.html', {'saved_objs': saved_objs})

# VIEW APPLICANTS (EMPLOYER)
@login_required
def applicants_list(request, job_id):
    """Employers can view and update the status of applicants for their jobs."""
    profile = Profile.objects.get(user=request.user)
    job = get_object_or_404(Job, id=job_id)

    # Permission check
    if profile.user_type != 'employer' or job.employer.id != profile.id:
        return redirect('home')

    applicants = Application.objects.filter(job=job).select_related('applicant')

    # Handle status update
    if request.method == 'POST':
        app_id = request.POST.get('app_id')
        new_status = request.POST.get('status')
        app = get_object_or_404(Application, id=app_id, job=job)
        app.status = new_status
        app.save()
        messages.success(request, f"Applicant status updated to '{new_status}'.")
        return redirect('applicants_list', job_id=job.id)

    return render(request, 'jobs/applicants.html', {
        'job': job,
        'applicants': applicants,
    })
