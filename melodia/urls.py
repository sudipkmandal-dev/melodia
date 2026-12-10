from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from music import views as music_views
from . import views as site_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', music_views.home_view, name='home'),
    path('accounts/', include('accounts.urls')),
    path('music/', include('music.urls')),
    path('notifications/', include('notifications.urls')),
    path('offers/', include('offers.urls')),
    path('premium/', site_views.premium_view, name='premium'),
    path('support/', site_views.support_view, name='support'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)