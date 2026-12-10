from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.db.models import Q
from .models import Song, Artist, Genre, Album, RecentlyPlayed, Favorite, Playlist, PlaylistSong
from analytics.models import MusicPlay, ListeningSession


def _common_context(request):
    genres = Genre.objects.all()
    return {'genres': genres}


def home_view(request):
    ctx = _common_context(request)
    ctx.update({
        'featured_songs': Song.objects.filter(is_featured=True, is_active=True).select_related('artist','album','genre')[:12],
        'trending_songs': Song.objects.filter(is_trending=True, is_active=True).select_related('artist','album','genre')[:12],
        'new_releases': Song.objects.filter(is_new_release=True, is_active=True).select_related('artist','album','genre')[:12],
        'popular_songs': Song.objects.filter(is_active=True).select_related('artist','album','genre').order_by('-play_count')[:12],
        'albums': Album.objects.select_related('artist').all()[:10],
        'artists': Artist.objects.filter(is_active=True)[:12],
        'recently_played': RecentlyPlayed.objects.filter(user=request.user).select_related('song','song__artist')[:8] if request.user.is_authenticated else [],
        'more_music': Song.objects.filter(is_active=True).select_related('artist').order_by('-created_at')[:10],
    })
    return render(request, 'home.html', ctx)


def collection_view(request, kind):
    labels = {'featured':'Featured Songs','trending':'Trending Now','new':'New Releases','popular':'Popular Songs','albums':'Albums','artists':'Artists'}
    qs = Song.objects.filter(is_active=True).select_related('artist','album','genre')
    if kind == 'featured': qs = qs.filter(is_featured=True)
    elif kind == 'trending': qs = qs.filter(is_trending=True)
    elif kind == 'new': qs = qs.filter(is_new_release=True)
    elif kind == 'popular': qs = qs.order_by('-play_count')
    elif kind == 'albums': return render(request,'collection.html',{'page_title':labels[kind],'albums':Album.objects.select_related('artist').all(),'genres':Genre.objects.all(),'collection_type':'albums'})
    elif kind == 'artists': return render(request,'collection.html',{'page_title':labels[kind],'artists':Artist.objects.filter(is_active=True),'genres':Genre.objects.all(),'collection_type':'artists'})
    return render(request, 'collection.html', {'page_title': labels.get(kind,'Music'), 'songs': qs, 'genres': Genre.objects.all(), 'collection_type':'songs'})


def explore_view(request):
    songs = Song.objects.filter(is_active=True).select_related('artist','genre','album')
    return render(request,'collection.html',{'page_title':'Explore Music','songs':songs,'genres':Genre.objects.all(),'collection_type':'songs','explore':True})


def search_view(request):
    q = request.GET.get('q','').strip()
    songs = Song.objects.filter(is_active=True).select_related('artist','genre','album')
    artists = Artist.objects.filter(is_active=True)
    albums = Album.objects.select_related('artist')
    if q:
        songs = songs.filter(Q(title__icontains=q)|Q(artist__name__icontains=q)|Q(album__title__icontains=q)|Q(genre__name__icontains=q))
        artists = artists.filter(Q(name__icontains=q))
        albums = albums.filter(Q(title__icontains=q)|Q(artist__name__icontains=q))
    return render(request,'search.html',{'q':q,'songs':songs,'artists':artists,'albums':albums,'genres':Genre.objects.all()})


def genre_view(request, genre_id):
    genre = get_object_or_404(Genre, id=genre_id)
    songs = Song.objects.filter(genre=genre,is_active=True).select_related('artist','album')
    return render(request,'collection.html',{'page_title':genre.name,'songs':songs,'genres':Genre.objects.all(),'collection_type':'songs','genre':genre})


def play_song(request, song_id):
    if not request.user.is_authenticated:
        return JsonResponse({'success':False,'login_required':True,'login_url':'/accounts/login/'}, status=401)
    song = get_object_or_404(Song, id=song_id, is_active=True)
    song.play_count += 1
    song.save(update_fields=['play_count'])
    RecentlyPlayed.objects.update_or_create(user=request.user, song=song, defaults={})
    MusicPlay.objects.create(user=request.user, song=song, source='web')
    ListeningSession.objects.create(user=request.user, song=song)
    return JsonResponse({'success':True,'song':{'id':song.id,'title':song.title,'artist':song.artist.name if song.artist else 'Unknown','album':song.album.title if song.album else '','cover':song.cover_source,'audio':song.audio_source,'duration':song.duration_display()}})


@login_required
def library_view(request):
    favorites = Favorite.objects.filter(user=request.user).select_related('song','song__artist')
    recent = RecentlyPlayed.objects.filter(user=request.user).select_related('song','song__artist')[:20]
    playlists = Playlist.objects.filter(user=request.user)
    albums = Album.objects.select_related('artist')[:10]
    return render(request,'library.html',{'favorites':favorites,'recent':recent,'playlists':playlists,'albums':albums,'genres':Genre.objects.all()})

@login_required
def favorites_view(request):
    favorites = Favorite.objects.filter(user=request.user).select_related('song','song__artist','song__album')
    return render(request,'collection.html',{'page_title':'Favorites','songs':[f.song for f in favorites],'genres':Genre.objects.all(),'collection_type':'songs','favorite_mode':True})

@login_required
def recent_view(request):
    recent = RecentlyPlayed.objects.filter(user=request.user).select_related('song','song__artist')
    return render(request,'collection.html',{'page_title':'Recently Played','recent':recent,'genres':Genre.objects.all(),'collection_type':'recent'})

@login_required
def toggle_favorite(request, song_id):
    song=get_object_or_404(Song,id=song_id,is_active=True)
    fav,created=Favorite.objects.get_or_create(user=request.user,song=song)
    if not created:
        fav.delete()
    else:
        from notifications.models import Notification
        Notification.objects.create(user=request.user, title='Song added to wishlist', message=f'{song.title} was added to your Favorites.', notification_type='wishlist', url='/music/favorites/')
    return JsonResponse({'success':True,'favorited':created})

@login_required
def favorite_status(request, song_id):
    return JsonResponse({'success':True,'favorited':Favorite.objects.filter(user=request.user,song_id=song_id).exists()})

@login_required
def playlists_view(request):
    playlists=Playlist.objects.filter(user=request.user).prefetch_related('songs')
    return render(request,'playlists.html',{'playlists':playlists,'genres':Genre.objects.all()})

@login_required
def create_playlist(request):
    if request.method=='POST':
        name=request.POST.get('name','').strip()
        if name:
            Playlist.objects.create(user=request.user,name=name)
    from django.shortcuts import redirect
    return redirect('music:playlists')

@login_required
def playlist_detail(request, playlist_id):
    playlist=get_object_or_404(Playlist,id=playlist_id,user=request.user)
    return render(request,'playlist_detail.html',{'playlist':playlist,'genres':Genre.objects.all()})

@login_required
def delete_playlist(request, playlist_id):
    playlist=get_object_or_404(Playlist,id=playlist_id,user=request.user)
    if request.method == 'POST':
        playlist.delete()
        return JsonResponse({'success': True})
    return JsonResponse({'success': False, 'error': 'POST required'}, status=405)

@login_required
def add_to_playlist(request, playlist_id, song_id):
    playlist=get_object_or_404(Playlist,id=playlist_id,user=request.user)
    song=get_object_or_404(Song,id=song_id,is_active=True)
    PlaylistSong.objects.get_or_create(playlist=playlist,song=song)
    return JsonResponse({'success':True})

@login_required
def remove_from_playlist(request, playlist_id, song_id):
    playlist=get_object_or_404(Playlist,id=playlist_id,user=request.user)
    PlaylistSong.objects.filter(playlist=playlist,song_id=song_id).delete()
    return JsonResponse({'success':True})


def artists_view(request):
    return collection_view(request,'artists')

def albums_view(request):
    return collection_view(request,'albums')
