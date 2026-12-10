from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from .models import Notification

@login_required
def notification_page(request):
    return render(request,'notifications.html',{'notifications':Notification.objects.filter(user=request.user)})

@login_required
def mark_all_read(request):
    if request.method=='POST':
        Notification.objects.filter(user=request.user,is_read=False).update(is_read=True)
    return JsonResponse({'success':True})

@login_required
def clear_all(request):
    if request.method=='POST':
        Notification.objects.filter(user=request.user).delete()
    return JsonResponse({'success':True})
