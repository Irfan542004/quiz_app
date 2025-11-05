# users/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profile
class UserRegisterForm(UserCreationForm):
    first_name = forms.CharField(max_length=150, required=True)
    last_name = forms.CharField(max_length=150, required=True)
    email = forms.EmailField(required=True)
    agree_to_terms = forms.BooleanField(
        required=True,
        label="I agree to the terms and conditions and privacy policy.",
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email')

    # Add this __init__ method to add classes to the widgets
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name != 'agree_to_terms':
                field.widget.attrs.update({'class': 'form-control form-control-lg'})
class UserUpdateForm(forms.ModelForm):
    """
    Form for updating basic user information like username and email.
    """
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']
class ProfileUpdateForm(forms.ModelForm):
    """
    Form for updating profile-specific information like avatar and bio.
    """
    class Meta:
        model = Profile
        fields = ['avatar', 'bio'] 