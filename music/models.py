from django.db import models
from django.contrib.auth.models import User


# ==========================================
# ARTIST MODEL
# ==========================================
class Artist(models.Model):
    """Music artist"""
    name = models.CharField(max_length=200, unique=True)
    photo = models.ImageField(upload_to='artists/photos/', blank=True, null=True)
    photo_url = models.URLField(blank=True, default='', help_text='Optional external image URL. Used when no image file is uploaded.')
    bio = models.TextField(blank=True, default='')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    @property
    def image_source(self):
        """Return a usable uploaded image URL, otherwise the external URL."""
        if self.photo and self.photo.name:
            try:
                if self.photo.storage.exists(self.photo.name):
                    return self.photo.url
            except (OSError, ValueError):
                pass
        return self.photo_url or ''

    def __str__(self):
        return self.name


# ==========================================
# GENRE MODEL
# ==========================================
class Genre(models.Model):
    """Music genre (Pop, Rock, Bollywood, etc.)"""
    name = models.CharField(max_length=50, unique=True)
    icon = models.CharField(
        max_length=50,
        blank=True,
        default='fa-music',
        help_text="FontAwesome icon class (e.g. fa-music, fa-guitar)"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


# ==========================================
# ALBUM MODEL
# ==========================================
class Album(models.Model):
    """Music album"""
    title = models.CharField(max_length=200)
    artist = models.ForeignKey(
        Artist, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='albums'
    )
    cover_image = models.ImageField(upload_to='albums/covers/', blank=True, null=True)
    release_date = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-release_date', '-created_at']

    def __str__(self):
        return f"{self.title} - {self.artist.name if self.artist else 'Unknown'}"


# ==========================================
# SONG MODEL
# ==========================================
class Song(models.Model):
    """Music track"""
    title = models.CharField(max_length=200)
    artist = models.ForeignKey(
        Artist, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='songs'
    )
    album = models.ForeignKey(
        Album, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='songs'
    )
    genre = models.ForeignKey(
        Genre, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='songs'
    )
    
    cover_image = models.ImageField(upload_to='songs/covers/', blank=True, null=True)
    cover_image_url = models.URLField(blank=True, default='', help_text='Optional external cover image URL. Used when no image file is uploaded.')
    audio_file = models.FileField(upload_to='songs/audio/', blank=True, null=True)
    audio_url = models.URLField(blank=True, default='', help_text='Optional external audio/song URL. Used when no audio file is uploaded.')
    lyrics = models.TextField(blank=True, default='')
    
    duration = models.PositiveIntegerField(default=0, help_text="Duration in seconds")
    
    # Category flags — admin choose korbe
    is_featured = models.BooleanField(default=False)
    is_trending = models.BooleanField(default=False)
    is_new_release = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    
    play_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.artist.name if self.artist else 'Unknown'}"
    
    @property
    def cover_source(self):
        """Return a usable cover URL without crashing on a missing upload."""
        if self.cover_image and self.cover_image.name:
            try:
                if self.cover_image.storage.exists(self.cover_image.name):
                    return self.cover_image.url
            except (OSError, ValueError):
                pass
        return self.cover_image_url or ''

    @property
    def audio_source(self):
        """Return a usable audio URL without crashing on a missing upload."""
        if self.audio_file and self.audio_file.name:
            try:
                if self.audio_file.storage.exists(self.audio_file.name):
                    return self.audio_file.url
            except (OSError, ValueError):
                pass
        return self.audio_url or ''

    def duration_display(self):
        """Convert seconds to mm:ss format"""
        if self.duration:
            mins = self.duration // 60
            secs = self.duration % 60
            return f"{mins}:{secs:02d}"
        return "0:00"


# ==========================================
# PLAYLIST MODEL
# ==========================================
class Playlist(models.Model):
    """User playlist"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='playlists')
    name = models.CharField(max_length=200)
    songs = models.ManyToManyField(Song, through='PlaylistSong', related_name='playlists')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.user.username}"


class PlaylistSong(models.Model):
    """Songs inside a playlist"""
    playlist = models.ForeignKey(Playlist, on_delete=models.CASCADE)
    song = models.ForeignKey(Song, on_delete=models.CASCADE)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['added_at']
        unique_together = ('playlist', 'song')


# ==========================================
# FAVORITE MODEL
# ==========================================
class Favorite(models.Model):
    """User favorite songs"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    song = models.ForeignKey(Song, on_delete=models.CASCADE, related_name='favorited_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ('user', 'song')

    def __str__(self):
        return f"{self.user.username} - {self.song.title}"


# ==========================================
# RECENTLY PLAYED MODEL
# ==========================================
class RecentlyPlayed(models.Model):
    """Track user's recently played songs"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recently_played')
    song = models.ForeignKey(Song, on_delete=models.CASCADE, related_name='recent_plays')
    played_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-played_at']
        unique_together = ('user', 'song')

    def __str__(self):
        return f"{self.user.username} - {self.song.title}"