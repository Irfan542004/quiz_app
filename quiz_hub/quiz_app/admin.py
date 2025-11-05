from django.contrib import admin
from .models import Quiz,Question,Choice
from .models import Achievement, UserAchievement
# Register your models here.
admin.site.register(Quiz)
admin.site.register(Question)
admin.site.register(Choice)