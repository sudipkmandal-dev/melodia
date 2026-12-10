from django.db import models
from django.utils import timezone
class Offer(models.Model):
    title=models.CharField(max_length=180)
    description=models.TextField(blank=True)
    discount_percent=models.PositiveIntegerField(default=0)
    valid_from=models.DateTimeField(default=timezone.now)
    valid_until=models.DateTimeField()
    is_active=models.BooleanField(default=True)
    created_at=models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.title
    @property
    def is_valid(self): return self.is_active and self.valid_from <= timezone.now() <= self.valid_until
class Coupon(models.Model):
    code=models.CharField(max_length=40,unique=True)
    description=models.CharField(max_length=255,blank=True)
    discount_percent=models.PositiveIntegerField(default=0)
    valid_from=models.DateTimeField(default=timezone.now)
    valid_until=models.DateTimeField()
    usage_limit=models.PositiveIntegerField(default=0,help_text='0 = unlimited')
    used_count=models.PositiveIntegerField(default=0)
    is_active=models.BooleanField(default=True)
    def __str__(self): return self.code
    @property
    def is_valid(self): return self.is_active and self.valid_from <= timezone.now() <= self.valid_until and (self.usage_limit == 0 or self.used_count < self.usage_limit)
