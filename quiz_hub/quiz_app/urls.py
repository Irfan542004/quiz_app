# quiz_app/urls.py
from django.urls import path
from . import views
urlpatterns = [
    path('select/', views.select_category_view, name='select_category'),
    path('select/<str:category>/', views.select_subcategory_view, name='select_subcategory'),
    path('create/', views.create_quiz_view, name='create_quiz'),
    path('take/<int:quiz_id>/', views.take_quiz_view, name='take_quiz'),
    # Add quiz_results URL later
    path('results/<int:quiz_id>/', views.quiz_results_view, name='quiz_results'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('leaderboard/', views.leaderboard_view, name='leaderboard'),
    path('retake/<int:quiz_id>/', views.retake_quiz_view, name='retake_quiz'),
    path('quiz-of-the-day/', views.quiz_of_the_day_view, name='quiz_of_the_day'),
    path('quick-start/<str:category>/', views.quick_start_quiz_view, name='quick_start_quiz'),
    path('get-hint/<int:question_id>/', views.get_hint_view, name='get_hint'),
    path('details/<int:quiz_id>/', views.quiz_details_view, name='quiz_details'),
    path('leaderboard/', views.leaderboard_view, {'time_frame': 'all'}, name='leaderboard_default'),
    path('leaderboard/<str:time_frame>/', views.leaderboard_view, name='leaderboard'),
    ] 