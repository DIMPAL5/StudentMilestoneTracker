from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User, StudentProfile, GuideProfile, CoordinatorProfile

class RegistrationForm(UserCreationForm):
    role = forms.ChoiceField(choices=[c for c in User.Role.choices if c[0] != 'ADMIN'], initial=User.Role.STUDENT)
    
    # Extra fields
    first_name = forms.CharField(max_length=150, required=True)
    last_name = forms.CharField(max_length=150, required=True)
    email = forms.EmailField(required=True)
    
    # Profile specific
    usn = forms.CharField(max_length=50, required=False, label="USN / Roll Number (For Students)")
    phone_number = forms.CharField(max_length=15, required=False)
    department = forms.CharField(max_length=100, required=False)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = UserCreationForm.Meta.fields + ('first_name', 'last_name', 'email', 'role')

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get("role")
        usn = cleaned_data.get("usn")
        
        if role == User.Role.STUDENT and not usn:
            self.add_error('usn', 'USN is required for students.')
        
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            role = self.cleaned_data.get('role')
            if role == User.Role.STUDENT:
                StudentProfile.objects.create(
                    user=user,
                    usn=self.cleaned_data.get('usn'),
                    phone_number=self.cleaned_data.get('phone_number'),
                    department=self.cleaned_data.get('department')
                )
            elif role == User.Role.GUIDE:
                GuideProfile.objects.create(
                    user=user,
                    phone_number=self.cleaned_data.get('phone_number'),
                    department=self.cleaned_data.get('department')
                )
            elif role == User.Role.COORDINATOR:
                CoordinatorProfile.objects.create(
                    user=user,
                    phone_number=self.cleaned_data.get('phone_number'),
                    department=self.cleaned_data.get('department')
                )
        return user

class CustomAuthForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'}))
