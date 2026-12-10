from django.contrib import admin
from .models import Offer,Coupon
@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    list_display=('title','discount_percent','valid_from','valid_until','is_active')
    list_filter=('is_active','valid_from','valid_until')
    search_fields=('title','description')
@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display=('code','discount_percent','valid_until','usage_limit','used_count','is_active')
    list_filter=('is_active','valid_until')
    search_fields=('code','description')
