from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from quiz_app.models import Quiz, UserAchievement  # Import models from the quiz_app
from .forms import UserRegisterForm, UserUpdateForm, ProfileUpdateForm
# --- Authentication Views ---
def register_view(request):
    """Handles user registration."""
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registration successful. Welcome to Quiz Hub!")
            return redirect("home")
        else:
            messages.error(request, "Unsuccessful registration. Please correct the errors below.")
    else:
        form = UserRegisterForm()
    return render(request, 'users/register.html', {'form': form})
def login_view(request):
    """Handles user login."""
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect("home")
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid username or password.")
    form = AuthenticationForm()
    return render(request, 'users/login.html', {'form': form})
def logout_view(request):
    """Handles user logout."""
    logout(request)
    return redirect("login")
# --- Profile View ---
# users/views.py
from quiz_app.models import Quiz, UserAchievement, UserProfile # Import UserProfile
from .forms import UserUpdateForm, ProfileUpdateForm
# users/views.py
@login_required
def profile_view(request):
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=user_profile)
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('profile')
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=user_profile)


    # --- Fetch Data for Display ---
    completed_quizzes = Quiz.objects.filter(user=request.user, completed=True).order_by('-created_at')
    user_achievements = UserAchievement.objects.filter(user=request.user).select_related('achievement')
    recent_quizzes = completed_quizzes[:5]

    # Calculate passing score for each recent quiz
    for quiz in recent_quizzes:
        total_questions = quiz.questions.count()
        quiz.is_passing_score = (quiz.score / total_questions) > 0.5 if total_questions > 0 else False

    context = {
        'u_form': u_form,
        'p_form': p_form,
        'user_profile': user_profile, # <-- Add this
        'completed_quizzes_count': user_profile.quizzes_completed,
        'average_score': user_profile.average_score,
        'total_score': user_profile.total_score,
        'user_achievements': user_achievements,
        'recent_quizzes': recent_quizzes,
    }
    return render(request, 'users/profile.html', context)