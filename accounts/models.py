from django.db import models
from django.contrib.auth.models import User


class Customer(models.Model):
    """
    Website er login user der jonno model.
    Django er built-in User er sathe linked (OneToOne).
    """
    
    # Link to Django's built-in User (for authentication)
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='customer_profile',
        null=True,
        blank=True,
    )
    
    # Basic info
    full_name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    mobile = models.CharField(max_length=15, unique=True, blank=True, null=True)
    date_of_birth = models.DateField(null=True, blank=True)
    address = models.TextField(blank=True, default='')
    
    # Status
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.full_name} ({self.email})"
    
    @property
    def first_name(self):
        """First name extract korar jonno (navbar er jonno)."""
        return self.full_name.split(' ')[0] if self.full_name else ''
    
    @property
    def last_name(self):
        """Last name extract korar jonno."""
        parts = self.full_name.split(' ', 1)
        return parts[1] if len(parts) > 1 else ''


class EmailOTP(models.Model):
    """
    Email OTP store korar jonno model.
    Signup verification ebong password reset — duitai ei model e store hobe.
    """
    
    PURPOSE_CHOICES = [
        ('verify', 'Email Verification'),
        ('reset', 'Password Reset'),
    ]
    
    email = models.EmailField(db_index=True)
    otp = models.CharField(max_length=6)
    purpose = models.CharField(max_length=20, choices=PURPOSE_CHOICES, default='verify')
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.email} - {self.otp} ({self.purpose})"
    
    def is_expired(self):
        """Check if OTP is expired (5 minutes)."""
        from django.utils import timezone
        from datetime import timedelta
        expiry_time = self.created_at + timedelta(minutes=5)
        return timezone.now() > expiry_time

class SupportRequest(models.Model):
    TOPIC_CHOICES = [
        ('account', 'Account & Login'),
        ('playback', 'Music Playback'),
        ('playlist', 'Playlist'),
        ('premium', 'Premium & Billing'),
        ('technical', 'Technical Issue'),
        ('other', 'Other'),
    ]
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='support_requests')
    name = models.CharField(max_length=150)
    email = models.EmailField()
    topic = models.CharField(max_length=30, choices=TOPIC_CHOICES)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=[('open','Open'),('in_progress','In Progress'),('resolved','Resolved')], default='open')
    admin_reply = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.get_topic_display()}"


class ReviewRating(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='melodia_reviews')
    name = models.CharField(max_length=150, blank=True, default='')
    email = models.EmailField(blank=True, default='')
    rating = models.PositiveSmallIntegerField()
    review = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.rating}/5 - {self.name or 'User'}"
