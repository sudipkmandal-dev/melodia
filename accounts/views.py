from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
import secrets

from .models import Customer, EmailOTP


OTP_EXPIRY_MINUTES = 5


# ==========================================
# HELPER FUNCTIONS
# ==========================================
def generate_otp():
    """Generate a cryptographically stronger 6-digit OTP."""
    return f'{secrets.randbelow(900000) + 100000:06d}'


def send_otp_email(email, otp, purpose='verify'):
    """Send OTP email. Returns True if sent, False otherwise."""
    if purpose == 'reset':
        subject = 'Reset your Melodia Password'
        message = (
            f'Your password reset code is: {otp}\n\n'
            f'This code will expire in {OTP_EXPIRY_MINUTES} minutes.\n'
            f'If you did not request this, please ignore this email.'
        )
    else:
        subject = 'Verify your Melodia Account'
        message = (
            f'Your OTP code is: {otp}\n\n'
            f'This code will expire in {OTP_EXPIRY_MINUTES} minutes.\n'
            f'If you did not request this, please ignore this email.'
        )
    
    if not getattr(settings, 'EMAIL_HOST_USER', '') or not getattr(settings, 'EMAIL_HOST_PASSWORD', ''):
        print('[EMAIL ERROR] EMAIL_HOST_USER / EMAIL_HOST_PASSWORD is not configured.')
        return False

    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"[EMAIL ERROR] Failed to send OTP to {email}: {e}")
        return False


def create_or_update_otp(email, purpose='verify'):
    """Create a new OTP in the database and return it."""
    EmailOTP.objects.filter(email=email, purpose=purpose).delete()
    
    otp = generate_otp()
    EmailOTP.objects.create(
        email=email,
        otp=otp,
        purpose=purpose,
        is_verified=False,
    )
    return otp


def verify_otp_from_db(email, entered_otp, purpose='verify'):
    """Verify OTP from database. Returns (is_valid, message, otp_obj)."""
    otp_obj = EmailOTP.objects.filter(
        email=email,
        purpose=purpose,
        is_verified=False,
    ).order_by('-created_at').first()
    
    if not otp_obj:
        return False, 'OTP not found. Please request a new one.', None
    
    # Expiry check
    if otp_obj.is_expired():
        otp_obj.delete()
        return False, 'OTP has expired. Please request a new one.', None
    
    if otp_obj.otp != entered_otp:
        return False, 'Invalid OTP. Please check and try again.', None
    
    return True, 'OTP verified successfully.', otp_obj


def generate_unique_username(email):
    """Generate a unique username from email."""
    base = email.split('@')[0]
    username = base
    counter = 1
    while User.objects.filter(username=username).exists():
        username = f"{base}{counter}"
        counter += 1
    return username


# ==========================================
# SIGNUP VIEW
# ==========================================
def signup_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')
        
        # ---- Validation ----
        if not all([full_name, email, password, confirm_password]):
            return render(request, 'accounts/signup.html', {
                'error': 'All fields are required.',
                'data': request.POST,
            })
        
        if password != confirm_password:
            return render(request, 'accounts/signup.html', {
                'error': 'Passwords do not match.',
                'data': request.POST,
            })
        
        # ✅ Customer already exists?
        if Customer.objects.filter(email=email).exists():
            return render(request, 'accounts/signup.html', {
                'error': 'Email already exists. Please login instead.',
                'data': request.POST,
            })
        
        # ✅ Django User already exists?
        if User.objects.filter(email__iexact=email).exists():
            return render(request, 'accounts/signup.html', {
                'error': 'An account with this email already exists.',
                'data': request.POST,
            })
        
        # Password validation
        try:
            validate_password(password)
        except ValidationError as e:
            return render(request, 'accounts/signup.html', {
                'error': ' '.join(e.messages),
                'data': request.POST,
            })
        
        # ---- Create Django User ----
        username = generate_unique_username(email)
        name_parts = full_name.split(' ', 1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ''
        
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
        )
        user.is_active = False
        user.save()
        
        # ---- Create Customer profile ----
        Customer.objects.create(
            user=user,
            full_name=full_name,
            email=email,
            is_verified=False,
        )
        
        # ---- Generate & send OTP ----
        otp = create_or_update_otp(email, purpose='verify')
        email_sent = send_otp_email(email, otp, purpose='verify')
        
        request.session['verify_email'] = email
        
        if not email_sent:
            return render(request, 'accounts/verify_otp.html', {
                'error': 'Failed to send OTP email. Please try resending.',
                'email': email,
            })
        
        return redirect('verify_otp')
    
    return render(request, 'accounts/signup.html')


# ==========================================
# VERIFY OTP VIEW (Signup)
# ==========================================
def verify_otp_view(request):
    email = request.session.get('verify_email')
    if not email:
        return redirect('signup')
    
    if request.method == 'POST':
        entered_otp = request.POST.get('otp', '').strip()
        is_valid, message, otp_obj = verify_otp_from_db(email, entered_otp, purpose='verify')
        
        if is_valid:
            otp_obj.is_verified = True
            otp_obj.save()
            
            # Activate only the User linked to this Customer.
            customer = Customer.objects.filter(email__iexact=email).select_related('user').first()
            user = customer.user if customer else None

            if user:
                user.is_active = True
                user.save(update_fields=['is_active'])

            # Mark customer as verified
            if customer:
                customer.is_verified = True
                customer.save(update_fields=['is_verified', 'updated_at'])
            
            # Cleanup session
            request.session.pop('verify_email', None)
            
            # ✅ Success message — user ke login page e pathano hocche
            messages.success(
                request,
                'Account verified successfully! Please login with your credentials. 🎵'
            )
            
            # ✅ Login page e redirect (Home na)
            return redirect('login')
        else:
            return render(request, 'accounts/verify_otp.html', {
                'error': message,
                'email': email,
            })
    
    # GET — send fresh OTP if none exists
    if not EmailOTP.objects.filter(email=email, purpose='verify', is_verified=False).exists():
        otp = create_or_update_otp(email, purpose='verify')
        send_otp_email(email, otp, purpose='verify')
    
    return render(request, 'accounts/verify_otp.html', {'email': email})

# ==========================================
# RESEND OTP VIEW
# ==========================================
def resend_otp_view(request):
    email = request.session.get('verify_email')
    if not email:
        return redirect('signup')
    
    otp = create_or_update_otp(email, purpose='verify')
    email_sent = send_otp_email(email, otp, purpose='verify')
    
    if email_sent:
        messages.success(request, f'A new OTP has been sent to {email}')
    else:
        messages.error(request, 'Failed to resend OTP. Please try again later.')
    
    return redirect('verify_otp')



# ==========================================
# LOGIN VIEW
# ==========================================
def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        
        if not email or not password:
            return render(request, 'accounts/login.html', {
                'error': 'Please enter both email and password.',
                'data': request.POST,
            })
        
        # Find user by email
        user = User.objects.filter(email__iexact=email).first()
        
        authenticated_user = None
        if user:
            authenticated_user = authenticate(
                request,
                username=user.username,
                password=password,
            )
        
        if authenticated_user is not None:
            # Website login is for Customer accounts only. Admin/superuser
            # accounts continue to use /admin/ and are not treated as customers.
            customer = Customer.objects.filter(
                user=authenticated_user,
                email__iexact=email,
            ).first()

            if customer is None:
                return render(request, 'accounts/login.html', {
                    'error': 'No customer account was found for this email.',
                    'data': request.POST,
                })

            if not authenticated_user.is_active or not customer.is_verified:
                # Not verified — send new OTP
                otp = create_or_update_otp(email, purpose='verify')
                email_sent = send_otp_email(email, otp, purpose='verify')
                request.session['verify_email'] = email

                if not email_sent:
                    return render(request, 'accounts/login.html', {
                        'error': 'Your account is not verified and the verification code could not be sent. Please check the email configuration.',
                        'data': request.POST,
                    })

                return redirect('verify_otp')

            login(request, authenticated_user)
            messages.success(request, f'Welcome back, {authenticated_user.first_name or authenticated_user.username}! 🎵')
            return redirect('home')
        else:
            return render(request, 'accounts/login.html', {
                'error': 'Invalid email or password.',
                'data': request.POST,
            })
    
    return render(request, 'accounts/login.html')


# ==========================================
# LOGOUT VIEW
# ==========================================
def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('login')   # ✅ Home na, login e redirect


# ==========================================
# FORGOT PASSWORD — STEP 1: Request
# ==========================================
def forgot_password_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        
        if not email:
            return render(request, 'accounts/forgot_password.html', {
                'error': 'Please enter your email.',
            })
        
        if not Customer.objects.filter(email=email).exists():
            return render(request, 'accounts/forgot_password.html', {
                'error': 'No account found with this email.',
                'data': request.POST,
            })
        
        otp = create_or_update_otp(email, purpose='reset')
        email_sent = send_otp_email(email, otp, purpose='reset')
        
        if not email_sent:
            return render(request, 'accounts/forgot_password.html', {
                'error': 'Failed to send reset code. Please try again.',
                'data': request.POST,
            })
        
        request.session['reset_email'] = email
        return redirect('reset_verify_otp')
    
    return render(request, 'accounts/forgot_password.html')


# ==========================================
# FORGOT PASSWORD — STEP 2: Verify OTP
# ==========================================
def reset_verify_otp_view(request):
    email = request.session.get('reset_email')
    if not email:
        return redirect('forgot_password')
    
    if request.method == 'POST':
        entered_otp = request.POST.get('otp', '').strip()
        is_valid, message, otp_obj = verify_otp_from_db(email, entered_otp, purpose='reset')
        
        if is_valid:
            otp_obj.is_verified = True
            otp_obj.save()
            request.session['reset_verified'] = True
            return redirect('reset_password')
        else:
            return render(request, 'accounts/reset_verify_otp.html', {
                'error': message,
                'email': email,
            })
    
    return render(request, 'accounts/reset_verify_otp.html', {'email': email})


# ==========================================
# FORGOT PASSWORD — STEP 3: Reset Password
# ==========================================
def reset_password_view(request):
    email = request.session.get('reset_email')
    if not email or not request.session.get('reset_verified'):
        return redirect('forgot_password')
    
    if request.method == 'POST':
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')
        
        if not password or not confirm_password:
            return render(request, 'accounts/reset_password.html', {
                'error': 'Both fields are required.',
                'email': email,
            })
        
        if password != confirm_password:
            return render(request, 'accounts/reset_password.html', {
                'error': 'Passwords do not match.',
                'email': email,
            })
        
        try:
            validate_password(password)
        except ValidationError as e:
            return render(request, 'accounts/reset_password.html', {
                'error': ' '.join(e.messages),
                'email': email,
            })
        
        # Update password on Django's User model
        try:
            user = User.objects.get(email__iexact=email)
            user.set_password(password)
            user.save()
        except User.DoesNotExist:
            return render(request, 'accounts/reset_password.html', {
                'error': 'User not found. Please try again.',
                'email': email,
            })
        
        # Cleanup
        EmailOTP.objects.filter(email=email, purpose='reset').delete()
        request.session.pop('reset_email', None)
        request.session.pop('reset_verified', None)
        
        # ✅ Success message + redirect
        messages.success(
            request,
            'Password reset successful! Please login with your new password.'
        )
        return redirect('login')   # ✅ render na, redirect
    
    return render(request, 'accounts/reset_password.html', {'email': email})