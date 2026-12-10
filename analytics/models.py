from django.conf import settings
from django.db import models
from music.models import Song

class ListeningSession(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='listening_sessions')
    song = models.ForeignKey(Song, on_delete=models.CASCADE, related_name='listening_sessions')
    started_at = models.DateTimeField(auto_now_add=True)
    seconds_listened = models.PositiveIntegerField(default=0)
    completed = models.BooleanField(default=False)

    class Meta:
        ordering = ['-started_at']

    def __str__(self):
        return f'{self.user} — {self.song}'

class MusicPlay(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='music_plays')
    song = models.ForeignKey(Song, on_delete=models.CASCADE, related_name='analytics_plays')
    played_at = models.DateTimeField(auto_now_add=True)
    source = models.CharField(max_length=40, default='web')

    class Meta:
        ordering = ['-played_at']

    def __str__(self):
        return f'{self.song.title} — {self.played_at:%Y-%m-%d %H:%M}'
