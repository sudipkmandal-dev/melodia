from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.contrib.auth.models import User

from .models import Customer, EmailOTP, SupportRequest, ReviewRating


# ==========================================
# DJANGO USER ADMIN
# ==========================================
# Customer accounts also use Django's built-in User model for authentication.
# Keep those technical User rows out of the admin User list; only users created
# as Django superusers (python manage.py createsuperuser) are shown here.
try:
    admin.site.unregister(User)
except admin.sites.NotRegistered:
    pass


@admin.register(User)
class AdminUserAdmin(DjangoUserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'is_superuser', 'is_active')
    list_filter = ('is_superuser', 'is_staff', 'is_active')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('username',)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.filter(is_superuser=True)


# ==========================================
# CUSTOMER ADMIN
# ==========================================
@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = (
        'full_name', 'email', 'mobile', 'is_verified',
        'user', 'created_at',
    )
    list_filter = ('is_verified', 'created_at')
    search_fields = ('full_name', 'email', 'mobile')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('Basic Info', {
            'fields': ('user', 'full_name', 'email', 'mobile')
        }),
        ('Personal Details', {
            'fields': ('date_of_birth', 'address')
        }),
        ('Status', {
            'fields': ('is_verified', 'created_at', 'updated_at')
        }),
    )


# ==========================================
# EMAIL OTP ADMIN
# ==========================================
@admin.register(EmailOTP)
class EmailOTPAdmin(admin.ModelAdmin):
    list_display = ('email', 'purpose', 'is_verified', 'created_at', 'status')
    list_filter = ('purpose', 'is_verified', 'created_at')
    search_fields = ('email',)
    ordering = ('-created_at',)
    readonly_fields = ('otp', 'created_at')

    def status(self, obj):
        return 'Expired' if obj.is_expired() and not obj.is_verified else ('Verified' if obj.is_verified else 'Active')

    status.short_description = 'Status'


@admin.register(SupportRequest)
class SupportRequestAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'topic', 'status', 'created_at')
    list_filter = ('topic', 'status', 'created_at')
    search_fields = ('name', 'email', 'message')
    readonly_fields = ('user', 'created_at', 'updated_at')
    list_editable = ('status',)


@admin.register(ReviewRating)
class ReviewRatingAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'rating', 'review_preview', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('name', 'email', 'review')
    readonly_fields = ('user', 'created_at')

    def review_preview(self, obj):
        return obj.review[:80] + ('…' if len(obj.review) > 80 else '')
    review_preview.short_description = 'Review'
