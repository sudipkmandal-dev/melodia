from django.contrib import admin
from .models import Artist, Genre, Album, Song, Playlist, PlaylistSong, Favorite, RecentlyPlayed


@admin.register(Artist)
class ArtistAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name',)
    ordering = ('name',)

    fieldsets = (
        ('Artist Info', {
            'fields': ('name', 'photo', 'photo_url', 'bio')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon', 'created_at')
    search_fields = ('name',)
    ordering = ('name',)


@admin.register(Album)
class AlbumAdmin(admin.ModelAdmin):
    list_display = ('title', 'artist', 'release_date', 'created_at')
    list_filter = ('release_date',)
    search_fields = ('title', 'artist__name')
    ordering = ('-created_at',)


@admin.register(Song)
class SongAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'artist', 'album', 'genre',
        'duration_display', 'is_featured', 'is_trending',
        'is_new_release', 'is_active', 'play_count'
    )
    list_filter = (
        'is_featured', 'is_trending', 'is_new_release',
        'is_active', 'genre', 'created_at'
    )
    search_fields = ('title', 'artist__name', 'album__title')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('title', 'artist', 'album', 'genre')
        }),
        ('Files', {
            'fields': ('cover_image', 'cover_image_url', 'audio_file', 'audio_url', 'lyrics'),
            'description': 'Upload local files OR paste external URLs. If both are provided, the uploaded file is used first.',
        }),
        ('Metadata', {
            'fields': ('duration',),
        }),
        ('Categories', {
            'fields': ('is_featured', 'is_trending', 'is_new_release'),
            'description': 'Choose where this song will appear on the home page'
        }),
        ('Status', {
            'fields': ('is_active', 'play_count'),
        }),
    )


@admin.register(Playlist)
class PlaylistAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'created_at')
    search_fields = ('name', 'user__username')
    ordering = ('-created_at',)


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'song', 'created_at')
    search_fields = ('user__username', 'song__title')


@admin.register(RecentlyPlayed)
class RecentlyPlayedAdmin(admin.ModelAdmin):
    list_display = ('user', 'song', 'played_at')
    list_filter = ('played_at',)
    search_fields = ('user__username', 'song__title')