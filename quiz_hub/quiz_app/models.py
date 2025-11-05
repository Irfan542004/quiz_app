# quiz_app/models.py
from django.db import models
from django.contrib.auth.models import User

class Quiz(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='quizzes')
    category = models.CharField(max_length=100)
    subcategory = models.CharField(max_length=100)
    difficulty = models.CharField(max_length=10)
    score = models.IntegerField(default=0)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
     return f"{self.subcategory} Quiz for {self.user.username}"

class Question(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    text = models.CharField(max_length=1000)
    explanation = models.TextField(blank=True)
    reference_link = models.URLField(blank=True, null=True) # Add this line
    def __str__(self):
        return self.text

class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices')
    text = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return self.text

# --- ADD THIS MODEL ---
class UserAnswer(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_choice = models.ForeignKey(Choice, on_delete=models.CASCADE)
     
    def __str__(self):
        return f"{self.user.username}'s answer to '{self.question.text}'"
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    total_score = models.IntegerField(default=0)
    quizzes_completed = models.IntegerField(default=0)
    average_score = models.FloatField(default=0.0)
    total_questions_answered = models.IntegerField(default=0)
    previous_rank = models.IntegerField(null=True, blank=True)
    performance_data = models.JSONField(default=dict)
    current_streak = models.IntegerField(default=0)
    last_quiz_completed_date = models.DateTimeField(null=True, blank=True)
    completed_categories = models.JSONField(default=list) # Add this line-----------  
    # Make sure this line exists
    def __str__(self):
        return f"{self.user.username}'s Profile"
# quiz_app/models.py
class Achievement(models.Model):
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=255)
    icon = models.CharField(max_length=10) # For the emoji 🌐
    def __str__(self):
        return self.name

class UserAchievement(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="achievements")
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE)
    awarded_at = models.DateTimeField(auto_now_add=True)
 
    class Meta:
        unique_together = ('user', 'achievement')

    def __str__(self):
        return f"{self.user.username} - {self.achievement.name}"
