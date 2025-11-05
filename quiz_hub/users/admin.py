from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import Profile

class ProfileInline(admin.StackedInline):
    """
    Defines an inline admin descriptor for the Profile model.
    This allows editing a Profile on the same page as its linked User.
    """
    model = Profile
    can_delete = False
    verbose_name_plural = 'Profile'

class UserAdmin(BaseUserAdmin):
    """
    Extends the default User admin to include the Profile inline.
    """
    inlines = (ProfileInline,)

# Unregister the default User admin and re-register it with our custom one.
admin.site.unregister(User)
admin.site.register(User, UserAdmin)
