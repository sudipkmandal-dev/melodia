from .models import Notification

def notification_context(request):
    if not request.user.is_authenticated:
        return {'notifications': [], 'unread_notification_count': 0}
    qs=Notification.objects.filter(user=request.user)
    return {'notifications':qs[:12], 'unread_notification_count':qs.filter(is_read=False).count()}
