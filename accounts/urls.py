from django.urls import path
from . import views

urlpatterns = [
    # Signup & Login
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # OTP Verification
    path('verify-otp/', views.verify_otp_view, name='verify_otp'),
    path('resend-otp/', views.resend_otp_view, name='resend_otp'),
    
    # Forgot Password
    path('forgot-password/', views.forgot_password_view, name='forgot_password'),
    path('reset-verify-otp/', views.reset_verify_otp_view, name='reset_verify_otp'),
    path('reset-password/', views.reset_password_view, name='reset_password'),
]