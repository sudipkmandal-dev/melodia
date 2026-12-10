from django.urls import path
from . import views
app_name='music'
urlpatterns=[
 path('play/<int:song_id>/',views.play_song,name='play_song'),
 path('explore/',views.explore_view,name='explore'),
 path('search/',views.search_view,name='search'),
 path('featured/',views.collection_view,{'kind':'featured'},name='featured'),
 path('trending/',views.collection_view,{'kind':'trending'},name='trending'),
 path('new-releases/',views.collection_view,{'kind':'new'},name='new_releases'),
 path('popular/',views.collection_view,{'kind':'popular'},name='popular'),
 path('albums/',views.albums_view,name='albums'),
 path('artists/',views.artists_view,name='artists'),
 path('genre/<int:genre_id>/',views.genre_view,name='genre'),
 path('library/',views.library_view,name='library'),
 path('favorites/',views.favorites_view,name='favorites'),
 path('recently-played/',views.recent_view,name='recent'),
 path('playlists/',views.playlists_view,name='playlists'),
 path('playlists/create/',views.create_playlist,name='create_playlist'),
 path('playlists/<int:playlist_id>/',views.playlist_detail,name='playlist_detail'),
 path('playlists/<int:playlist_id>/add/<int:song_id>/',views.add_to_playlist,name='add_to_playlist'),
 path('playlists/<int:playlist_id>/remove/<int:song_id>/',views.remove_from_playlist,name='remove_from_playlist'),
 path('playlists/<int:playlist_id>/delete/',views.delete_playlist,name='delete_playlist'),
 path('favorite/<int:song_id>/',views.toggle_favorite,name='toggle_favorite'),
 path('favorite/<int:song_id>/status/',views.favorite_status,name='favorite_status'),
]
