from django.contrib.auth.signals import user_logged_in
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from music.models import Song
from offers.models import Offer, Coupon
from .models import Notification

@receiver(user_logged_in)
def login_notification(sender, request, user, **kwargs):
    Notification.objects.create(user=user, title='New login detected', message='You have successfully logged in to Melodia.', notification_type='login', url='/')

@receiver(post_save, sender=Song)
def song_notification(sender, instance, created, **kwargs):
    if not created or not instance.is_active:
        return
    users = User.objects.filter(is_active=True, customer_profile__is_verified=True)
    Notification.objects.bulk_create([
        Notification(user=u, title='New song added', message=f'{instance.title} is now available on Melodia.', notification_type='song', url='/')
        for u in users
    ])

@receiver(post_save, sender=Offer)
def offer_notification(sender, instance, created, **kwargs):
    if not created or not instance.is_active:
        return
    users = User.objects.filter(is_active=True, customer_profile__is_verified=True)
    Notification.objects.bulk_create([
        Notification(user=u, title='New offer available', message=instance.title, notification_type='offer', url='/offers/')
        for u in users
    ])

@receiver(post_save, sender=Coupon)
def coupon_notification(sender, instance, created, **kwargs):
    if not created or not instance.is_active:
        return
    users = User.objects.filter(is_active=True, customer_profile__is_verified=True)
    Notification.objects.bulk_create([
        Notification(user=u, title='New coupon available', message=f'Coupon {instance.code} is now available.', notification_type='offer', url='/offers/')
        for u in users
    ])
