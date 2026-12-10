from .models import Song, Genre, Playlist


def music_shell_context(request):
    songs = list(Song.objects.filter(is_active=True).select_related('artist').order_by('-created_at'))
    player_queue = []
    for song in songs:
        player_queue.append({
            'id': song.id,
            'title': song.title,
            'artist': song.artist.name if song.artist else 'Unknown Artist',
            'cover': song.cover_source,
            'audio': song.audio_source,
            'duration': song.duration_display(),
        })
    return {
        'shell_genres': Genre.objects.all(),
        'shell_more_music': songs[:12],
        'shell_playlists': Playlist.objects.filter(user=request.user) if request.user.is_authenticated else [],
        'player_queue_data': player_queue,
    }
