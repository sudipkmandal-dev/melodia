from django.contrib import admin
from .models import ListeningSession, MusicPlay

@admin.register(ListeningSession)
class ListeningSessionAdmin(admin.ModelAdmin):
    list_display = ('user', 'song', 'started_at', 'seconds_listened', 'completed')
    list_filter = ('completed', 'started_at')
    search_fields = ('user__username', 'song__title', 'song__artist__name')
    readonly_fields = ('started_at',)

@admin.register(MusicPlay)
class MusicPlayAdmin(admin.ModelAdmin):
    list_display = ('song', 'user', 'source', 'played_at')
    list_filter = ('source', 'played_at')
    search_fields = ('song__title', 'user__username')
    readonly_fields = ('played_at',)
