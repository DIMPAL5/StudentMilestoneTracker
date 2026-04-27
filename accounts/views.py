import random
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from django.core.mail import send_mail

from .forms import RegistrationForm, CustomAuthForm
from .models import User, PasswordResetOTP

def login_view(request):
    if request.user.is_authenticated:
        return redirect('projects:dashboard')
        
    if request.method == 'POST':
        form = CustomAuthForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('projects:dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = CustomAuthForm()
    
    return render(request, 'accounts/login.html', {'form': form})

def register_view(request):
    if request.user.is_authenticated:
        return redirect('projects:dashboard')
        
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registration successful!")
            return redirect('projects:dashboard')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = RegistrationForm()
        
    return render(request, 'accounts/register.html', {'form': form})

@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "You have successfully logged out.")
    return redirect('accounts:login')

def forgot_password_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        try:
            user = User.objects.get(username=username)
            otp = str(random.randint(100000, 999999))
            
            # Store OTP
            PasswordResetOTP.objects.filter(user=user).delete()
            PasswordResetOTP.objects.create(
                user=user,
                otp=otp,
                expires_at=timezone.now() + timedelta(minutes=10)
            )
            
            # Send Email
            if user.email:
                send_mail(
                    'Your Password Reset OTP',
                    f'Your OTP is: {otp}. It is valid for 10 minutes.',
                    'noreply@projecttracker.com',
                    [user.email],
                    fail_silently=False,
                )
            
            request.session['reset_username'] = username
            messages.success(request, "OTP has been sent to your registered email.")
            return redirect('accounts:verify_otp')
        except User.DoesNotExist:
            messages.error(request, "User not found.")
            
    return render(request, 'accounts/forgot_password.html')

def verify_otp_view(request):
    if 'reset_username' not in request.session:
        return redirect('accounts:forgot_password')
        
    if request.method == 'POST':
        otp_input = request.POST.get('otp')
        username = request.session['reset_username']
        
        try:
            user = User.objects.get(username=username)
            otp_record = PasswordResetOTP.objects.filter(user=user).latest('created_at')
            
            if otp_record.otp == otp_input and otp_record.expires_at > timezone.now():
                request.session['otp_verified'] = True
                return redirect('accounts:reset_password')
            else:
                messages.error(request, "Invalid or expired OTP.")
        except (User.DoesNotExist, PasswordResetOTP.DoesNotExist):
            messages.error(request, "Error verifying OTP.")
            
    return render(request, 'accounts/verify_otp.html')

def reset_password_view(request):
    if not request.session.get('otp_verified') or 'reset_username' not in request.session:
        return redirect('accounts:forgot_password')
        
    if request.method == 'POST':
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        
        if new_password and new_password == confirm_password:
            username = request.session['reset_username']
            user = User.objects.get(username=username)
            user.set_password(new_password)
            user.save()
            
            # Cleanup session and OTPs
            PasswordResetOTP.objects.filter(user=user).delete()
            if 'reset_username' in request.session:
                del request.session['reset_username']
            if 'otp_verified' in request.session:
                del request.session['otp_verified']
            
            messages.success(request, "Password has been reset successfully. You can now login.")
            return redirect('accounts:login')
        else:
            messages.error(request, "Passwords do not match.")
            
    return render(request, 'accounts/reset_password.html')
