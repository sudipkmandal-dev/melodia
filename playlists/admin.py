from django.contrib import admin
from music.models import Playlist, Favorite, RecentlyPlayed, PlaylistSong

for model in (Playlist, Favorite, RecentlyPlayed):
    try: admin.site.unregister(model)
    except admin.sites.NotRegistered: pass

class PlaylistProxy(Playlist):
    class Meta:
        proxy=True
        app_label='playlists'
        verbose_name='Playlists'
        verbose_name_plural='Playlists'
class FavoriteProxy(Favorite):
    class Meta:
        proxy=True
        app_label='playlists'
        verbose_name='Favorites'
        verbose_name_plural='Favorites'
class PlaylistSongProxy(PlaylistSong):
    class Meta:
        proxy=True
        app_label='playlists'
        verbose_name='Playlist songs'
        verbose_name_plural='Playlist songs'
class RecentlyPlayedProxy(RecentlyPlayed):
    class Meta:
        proxy=True
        app_label='playlists'
        verbose_name='Recently played'
        verbose_name_plural='Recently played'

@admin.register(PlaylistProxy)
class PlaylistAdmin(admin.ModelAdmin):
    list_display=('name','user','created_at')
    search_fields=('name','user__username')
@admin.register(FavoriteProxy)
class FavoriteAdmin(admin.ModelAdmin):
    list_display=('user','song','created_at')
    search_fields=('user__username','song__title')

@admin.register(PlaylistSongProxy)
class PlaylistSongAdmin(admin.ModelAdmin):
    list_display=('playlist','song','added_at')
    search_fields=('playlist__name','song__title')

@admin.register(RecentlyPlayedProxy)
class RecentlyPlayedAdmin(admin.ModelAdmin):
    list_display=('user','song','played_at')
    search_fields=('user__username','song__title')
