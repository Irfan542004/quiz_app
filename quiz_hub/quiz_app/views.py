
from django.contrib.auth.decorators import login_required
from django.conf import settings
from .models import Quiz, Question, Choice
from .models import Quiz, UserAnswer 
from .models import Quiz ,UserProfile
from django.utils import timezone
from datetime import timedelta
from .models import Achievement, UserAchievement
from django.shortcuts import render, redirect, get_object_or_404 
from django.http import JsonResponse
import openai
import json
from django.utils import timezone
from datetime import timedelta
from django.db.models import Avg, Count
from .models import Quiz, UserProfile
from collections import defaultdict
from django.utils import timezone
from datetime import timedelta
from django.db.models import Sum, Count
from django.contrib.auth.models import User
from .models import UserProfile, Quiz 
from .models import UserProfile # Make sure this is imported 
import random
from datetime import date
from django.contrib import messages
from .models import Quiz
CATEGORIES = {
    'Academic': ['Mathematics','Physics', 'Chemistry', 'History','Languages and Literature','Psychology','Biochemistry','Engineering and Technology','Social Sciences'],
    'Entertainment': ['Movies & TV', 'Music', 'Video Games', 'Sports','cricket','Genres','Animated films','Franchises','Social media'],
    'General Knowledge': ['Science', 'Geography', 'Current Events', 'Technology','food and drink','National Affairs','Important Days','World GK','National GK'],
    'History':['Ramayanam', 'Mahabharatam','Ancient History','Medieval History','Contemporary History','Historical Places and Wonders','Modern History','History of Science','Biographical History'],
} 
@login_required
def select_category_view(request):
    context = {'categories_with_subcats': CATEGORIES}
    return render(request, 'quiz_app/select_category.html', context)
@login_required
def select_subcategory_view(request, category):
    subcategories = CATEGORIES.get(category)
    if not subcategories:
        return redirect('select_category')
    context = {
        'category': category,
        'subcategories': subcategories
    }
    return render(request, 'quiz_app/select_subcategory.html', context)
@login_required
def create_quiz_view(request):
    if request.method == 'POST':
        category = request.POST.get('category')
        subcategory = request.POST.get('subcategory')
        difficulty = request.POST.get('difficulty')
        num_questions_str = request.POST.get('num_questions')
        try: 
            num_questions = int(num_questions_str)
        except (ValueError, TypeError):
            num_questions = 10
        prompt = f"""
        Create a {num_questions}-question multiple-choice quiz about {subcategory} ({category}) at a {difficulty} difficulty level.
        Return ONLY a valid JSON list of objects. Each object must have:
        - "question": The question text.
        - "options": A list of exactly 4 strings.
        - "answer": The string of the correct option.
        - "explanation": A concise explanation for why the answer is correct.
        - "reference_link": A valid URL to a reputable source for more information.
        Do not include any text, notes, or apologies outside of the JSON list.
        """
        try:
            openai.api_key = settings.OPENAI_API_KEY
            response = openai.chat.completions.create(model="gpt-3.5-turbo",messages=[{"role": "user", "content": prompt}])
            quiz_data_str = response.choices[0].message.content
            quiz_data = json.loads(quiz_data_str)
            print("---------- OpenAI Raw Response: ----------")
            print(quiz_data_str)
            print("------------------------------------------")
            quiz = Quiz.objects.create(user=request.user, category=category,subcategory=subcategory, difficulty=difficulty)
            for item in quiz_data:
                question = Question.objects.create(
                    quiz=quiz, 
                    text=item['question'], 
                    explanation=item.get('explanation', ''),
                    reference_link=item.get('reference_link', '')
                )
                for option_text in item['options']:
                    is_correct = (option_text == item['answer'])
                    Choice.objects.create(question=question, text=option_text, is_correct=is_correct)
            return redirect('quiz_details', quiz_id=quiz.id)
        except json.JSONDecodeError:
            error_message = "Failed to parse the response from the AI. The AI did not return valid JSON."
            return render(request, 'quiz_app/error.html', {'message': error_message})
        except Exception as e:
            return render(request, 'quiz_app/error.html', {'message': f"An unexpected error occurred: {e}"})
    return redirect('select_category')
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import timedelta
from .models import Quiz, Question, Choice, UserAnswer, UserProfile

@login_required
def take_quiz_view(request, quiz_id):
    """
    Handles both displaying the quiz and processing the submission.
    """
    quiz = Quiz.objects.get(id=quiz_id, user=request.user)
    if request.method == 'POST':
        score = 0
        for question in quiz.questions.all():
            selected_choice_id = request.POST.get(f'question_{question.id}')
            if selected_choice_id:
                selected_choice = Choice.objects.get(id=selected_choice_id)
                UserAnswer.objects.create(user=request.user,question=question,selected_choice=selected_choice)
                if selected_choice.is_correct:
                    score += 1
        quiz.score = score
        quiz.completed = True
        quiz.save()
        user_profile, created = UserProfile.objects.get_or_create(user=request.user)
        user_profile.total_score += score
        user_profile.quizzes_completed += 1
        total_questions_answered = user_profile.quizzes_completed * 5 
        if total_questions_answered > 0:
            user_profile.average_score = (user_profile.total_score / total_questions_answered) * 100
        today = timezone.now().date()
        if user_profile.last_quiz_completed_date:
            last_completion_date = user_profile.last_quiz_completed_date.date()
            delta = today - last_completion_date
            if delta.days == 1:
                user_profile.current_streak += 1  # Continue streak
            elif delta.days > 1:
                user_profile.current_streak = 1  # Reset streak
        else:
            user_profile.current_streak = 1      # First quiz
        user_profile.last_quiz_completed_date = timezone.now()
        user_profile.save() # Save all profile updates
        user_profile, created = UserProfile.objects.get_or_create(user=request.user)
        completed_cats = set(user_profile.completed_categories)
        current_category = quiz.category
        completed_cats.add(current_category)
        user_profile.completed_categories = list(completed_cats)
        user_profile.save()
        if len(completed_cats) >= 3:
            try: 
                polymath_achievement = Achievement.objects.get(name="Polymath")
                UserAchievement.objects.get_or_create(user=request.user, achievement=polymath_achievement)
                messages.success(request, "🏆 Achievement Unlocked! Polymath: Complete a quiz in 3 different main categories.")
            except Achievement.DoesNotExist:
                print("Polymath achievement not found in the database.")
        return redirect('quiz_results', quiz_id=quiz.id)
    return render(request, 'quiz_app/take_quiz.html', {'quiz': quiz})

@login_required
def quiz_results_view(request, quiz_id):
    quiz = Quiz.objects.get(id=quiz_id, user=request.user)
    user_answers = UserAnswer.objects.filter(user=request.user, question__quiz=quiz)
    answers_dict = {ua.question_id: ua.selected_choice for ua in user_answers}
    context = {'quiz': quiz,'answers_dict': answers_dict,}
    return render(request, 'quiz_app/quiz_results.html', context)
@login_required
def dashboard_view(request):
    user_quizzes = Quiz.objects.filter(user=request.user).order_by('-created_at')
    completed_quizzes = user_quizzes.filter(completed=True)
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)
    total_quizzes = user_quizzes.count()
    completed_quizzes_count = completed_quizzes.count()
    average_score_overall = user_profile.average_score # Get from profile
    streak_count = user_profile.current_streak
    latest_unfinished_quiz = user_quizzes.filter(completed=False).first()
    category_progress = defaultdict(lambda: {'total_score': 0, 'total_questions': 0, 'count': 0})
    subcategory_progress = defaultdict(lambda: {'total_score': 0, 'total_questions': 0, 'count': 0})
    for quiz in completed_quizzes.prefetch_related('questions'):
        num_questions = quiz.questions.count()
        if num_questions > 0:
            cat_data = category_progress[quiz.category]
            cat_data['total_score'] += quiz.score
            cat_data['total_questions'] += num_questions
            cat_data['count'] += 1
            subcat_key = f"{quiz.category} - {quiz.subcategory}"
            subcat_data = subcategory_progress[subcat_key]
            subcat_data['total_score'] += quiz.score
            subcat_data['total_questions'] += num_questions
            subcat_data['count'] += 1
            subcat_data['category'] = quiz.category
            subcat_data['subcategory'] = quiz.subcategory
    category_averages = {}
    for category, data in category_progress.items():
        if data['total_questions'] > 0:
            avg = (data['total_score'] / data['total_questions']) * 100
            category_averages[category] = {'average': avg, 'count': data['count']}
    subcategory_averages = {}
    sorted_subcat_keys = sorted(subcategory_progress.keys())
    for subcat_key in sorted_subcat_keys:
        data = subcategory_progress[subcat_key]
        if data['total_questions'] > 0:
            avg = (data['total_score'] / data['total_questions']) * 100
            subcategory_averages[subcat_key] = {'category': data['category'], 'subcategory': data['subcategory'],'average': avg, 'count': data['count']}
    context = {
        'quizzes': user_quizzes, # History
        'total_quizzes': total_quizzes,
        'completed_quizzes_count': completed_quizzes_count,
        'average_score_overall': average_score_overall, # Renamed for clarity
        'streak_count': streak_count, # Renamed for clarity
        'latest_unfinished_quiz': latest_unfinished_quiz,
        'category_averages': category_averages,
        'subcategory_averages': subcategory_averages,
    }
    return render(request, 'quiz_app/dashboard.html', context)
@login_required
def leaderboard_view(request, time_frame='all'):
    """
    Displays the leaderboard ranked by scores within a specific time frame.
    :param time_frame: 'weekly', 'monthly', or 'all' (default)
    """
    now = timezone.now()
    start_date = None
    title_suffix = "All Time"

    if time_frame == 'weekly':
        start_date = now.date() - timedelta(days=now.weekday())
        title_suffix = "This Week"
    elif time_frame == 'monthly':
        start_date = now.date().replace(day=1)
        title_suffix = "This Month"
    if start_date:
        leaderboard_query = Quiz.objects.filter(
            completed=True,
            created_at__gte=start_date 
        ).values(
            'user__username', 
            'user__profile__avatar' 
        ).annotate(
            period_score=Sum('score'), 
            period_quizzes=Count('id') 
        ).filter(
            period_score__gt=0 
        ).order_by(
            '-period_score' 
        )
    else:
        leaderboard_query = UserProfile.objects.filter(
            total_score__gt=0 # Only users with a score
        ).select_related( # Include related User and Profile for efficiency
            'user', 
            'user__profile' # Adjust this based on your Profile model location
        ).order_by(
            '-total_score'
        )[:100] # Limit all-time results for performance if needed
    leaderboard_data = []
    current_user_data = None
    current_user_rank = None
    top_n_results = list(leaderboard_query[:10])
    for rank, item in enumerate(top_n_results):
        rank_actual = rank + 1
        is_current_user = False
        if time_frame == 'all': # Handling UserProfile query result
            profile = item # item is a UserProfile object here
            user = profile.user
            score = profile.total_score
            quizzes = profile.quizzes_completed
            avatar_url = user.profile.avatar.url if hasattr(user, 'profile') else None 
            is_current_user = (user == request.user)
        else: # Handling aggregated query result (dictionary)
            user_username = item['user__username']
            score = item['period_score']
            quizzes = item['period_quizzes']
            is_current_user = (user_username == request.user.username) 
            avatar_path = item.get('user__profile__avatar')
            avatar_url = f"{settings.MEDIA_URL}{avatar_path}" if avatar_path else None # Construct full URL
            user = {'username': user_username} # Pass dict for now
        player_data = {
            'rank': rank_actual,
            'user': user, # Pass user object or dict
            'score': score,
            'quizzes_completed': quizzes,
            'avatar_url': avatar_url, # Pass constructed URL
            'is_current_user': is_current_user,
            # Add streak if needed (requires fetching UserProfile)
            # 'streak': UserProfile.objects.get(user__username=user_username).current_streak if time_frame != 'all' else profile.current_streak 
        }
        leaderboard_data.append(player_data)
        if is_current_user:
            current_user_data = player_data # Store if current user is in Top N
    context = {
        'leaderboard_data': leaderboard_data,
        # 'current_user_data': current_user_data, # Use this if you find rank outside Top N
        # 'current_user_rank': current_user_rank, # Use this if you find rank outside Top N
        'selected_time_frame': time_frame, # Pass the selected frame
        'title_suffix': title_suffix,      # Pass the title part
    }
    return render(request, 'quiz_app/leaderboard.html', context)
@login_required
def retake_quiz_view(request, quiz_id):
    # Find the original quiz to copy its settings
    """ Finds an old quiz and creates a new one with the same settings."""
    original_quiz = Quiz.objects.get(id=quiz_id)    
    # This is a simplified way to reuse your creation logic.
    # It sends a new POST request to your create_quiz_view.
    request.method = 'POST'
    request.POST = {
        'category': original_quiz.category,
        'subcategory': original_quiz.subcategory,
        'difficulty': original_quiz.difficulty,
        'csrfmiddlewaretoken': request.POST.get('csrfmiddlewaretoken') # Pass the token along
    }
    return create_quiz_view(request)
@login_required
def home_view(request):
    streak_count = 0
    if request.user.is_authenticated:
        profile = UserProfile.objects.filter(user=request.user).first()
        if profile:
            streak_count = profile.current_streak
             # --- NEW STREAK VALIDATION LOGIC ---
            if profile.last_quiz_completed_date:
                today = timezone.now().date()
                last_completion = profile.last_quiz_completed_date.date()
                delta = today - last_completion

                # If more than 1 day has passed, the streak is broken.
                if delta.days > 1:
                    # Reset the streak to 0 in the database
                    profile.current_streak = 0
                    profile.save()
            # --- END OF NEW LOGIC ---
    daily_quiz = _get_daily_quiz_template()
    context = {
        'streak_count': streak_count,
        'daily_quiz': daily_quiz, # Pass the quiz object to the template
    }
    return render(request, 'home.html', context)
def _get_daily_quiz_template():
    """
    Selects a deterministic "Quiz of the Day" based on the current date.
    Returns a Quiz object or None.
    """
    candidate_quizzes = Quiz.objects.filter(difficulty='Medium', completed=True).exclude(category='Custom')
    if not candidate_quizzes.exists():
        return None
    today = date.today()
    random.seed(today.toordinal())
    daily_quiz = random.choice(list(candidate_quizzes))
    random.seed() # Reset the seed so other random operations are not affected
    return daily_quiz
@login_required
def quiz_of_the_day_view(request):
    daily_quiz_template = _get_daily_quiz_template()
    if not daily_quiz_template:
        messages.error(request, "The Quiz of the Day is not available. Please try a different category!")
        return redirect('select_category')
    return retake_quiz_view(request, daily_quiz_template.id)
@login_required
def quick_start_quiz_view(request, category):
    subcategories = CATEGORIES.get(category)
    if not subcategories:
        messages.error(request, "Invalid category selected for Quick Start.")
        return redirect('select_category')
    # Select a random subcategory from the chosen category
    random_subcategory = random.choice(subcategories)
    # Reuse your existing create_quiz logic, forcing Medium difficulty
    # and a standard number of questions (e.g., 10)
    request.POST = {
        'category': category,
        'subcategory': random_subcategory,
        'difficulty': 'Medium', 
        'num_questions': 10,     
    }
    request.method = 'POST'
    return create_quiz_view(request)
@login_required
def get_hint_view(request, question_id):
    """Provides an AI-generated hint for a specific question."""
    # Use GET method check for clarity, although Fetch defaults to GET
    if request.method == 'GET': 
        question = get_object_or_404(Question, id=question_id)
        # Optional: Add check if the question belongs to a quiz the user is taking
        # if question.quiz.user != request.user:
        #     return JsonResponse({'error': 'Unauthorized access to hint.'}, status=403)

        prompt = f"""
        Given the multiple-choice question: "{question.text}"
        Provide a short, one-sentence hint that subtly guides towards the correct answer without giving it away or mentioning the specific options.
        Return ONLY the hint text, without any introductory phrases like "Here's a hint:".
        """
        try:
            openai.api_key = settings.OPENAI_API_KEY
            response = openai.chat.completions.create(
                model="gpt-3.5-turbo", # Or your preferred model
                messages=[{"role": "user", "content": prompt}],
                temperature=0.6, # Slightly creative hint
                max_tokens=50    # Limit hint length
            )
            hint_text = response.choices[0].message.content.strip()

            # Basic validation: ensure hint isn't empty or overly short
            if not hint_text or len(hint_text) < 5:
                 hint_text = "Try thinking about the core concept of the question." # Generic fallback

            return JsonResponse({'hint': hint_text})

        except Exception as e:
            print(f"Error getting hint from OpenAI: {e}") # Log the error server-side
            return JsonResponse({'error': 'Sorry, could not generate a hint at this moment.'}, status=500)

    # Return error if not a GET request
    return JsonResponse({'error': 'Invalid request method.'}, status=405)

@login_required
def quiz_details_view(request, quiz_id):
    """
    Displays the details of a generated quiz before the user starts it.
    """
    quiz = get_object_or_404(Quiz, id=quiz_id, user=request.user)
    num_questions = quiz.questions.count() 
    estimated_time_minutes = max(1, (num_questions + 4) // 5) 
    now = timezone.now()
    actual_time_limit_minutes = max(5, num_questions)
    context = {
        'quiz': quiz,
        'num_questions': num_questions,
        'estimated_time_minutes': estimated_time_minutes,
        'current_date': now.date(),
        'current_time': now.time(),
        'actual_time_limit_minutes': actual_time_limit_minutes,
        'current_datetime': timezone.now(),
    }
    return render(request, 'quiz_app/quiz_details.html', context)