from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    """
    Extends the default User model to store additional user information.
    A Profile is linked one-to-one with a User.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(max_length=500, blank=True, help_text="A short bio about yourself.")
    avatar = models.ImageField(default='default_avatar.jpg', upload_to='avatars')
    def __str__(self):
        return f'{self.user.username} Profile'
