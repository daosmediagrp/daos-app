#!/usr/bin/env python3
"""Bizzy Bee 'Watch Video' link (Jake, Dec 11, 2026).

On the artist page (#/artist/bizzy-bee) the song line should read
'DAOS Party Performance - Dec 5th — Watch Video' with the link going to
Bizzy Bee's YouTube performance https://youtu.be/Q_2J_Mnw1ms.

Bizzy Bee's Supabase song_submissions row still points at the ticket page
(the SQL update has not run yet), so this is a code override that works
immediately and does not depend on the row changing. General rule: any
stream_url that is a YouTube link shows 'Watch Video' instead of 'Listen';
non-YouTube links are untouched, and real song titles are untouched.
Applied in openArtist (artist vote page) and loadSelectedSongs.
"""
import io, sys

P = "/home/hatch/workspace/github-pages-daos-app/facebook-index.html"
src = io.open(P, encoding="utf-8").read()

# 1. Add the helper right after displaySongTitle.
old_helper = """function displaySongTitle(t){
  return String(t || '') === 'DAOS Party — Dec 5' ? 'DAOS Party Performance - Dec 5th' : t;
}"""
new_helper = """function displaySongTitle(t){
  return String(t || '') === 'DAOS Party — Dec 5' ? 'DAOS Party Performance - Dec 5th' : t;
}
/* Watch Video override (Jake, Dec 11, 2026): Bizzy Bee's DAOS Party
   performance video lives on YouTube, but his Supabase row still points
   at the ticket page until the SQL update runs — so the link is overridden
   here. Any YouTube stream_url shows 'Watch Video' instead of 'Listen';
   every other link keeps 'Listen'. */
var BIZZY_BEE_VIDEO_URL = 'https://youtu.be/Q_2J_Mnw1ms';
function songLinkHtml(s){
  var url = s.stream_url || '';
  var label = 'Listen';
  if (s.artist_name === 'Bizzy Bee' && (s.song_title === 'DAOS Party — Dec 5' || s.song_title === 'DAOS Party Performance - Dec 5th')) {
    url = BIZZY_BEE_VIDEO_URL;
    label = 'Watch Video';
  } else if (/youtu\\.be|youtube\\.com/.test(url)) {
    label = 'Watch Video';
  }
  if (!url) return '';
  return ' &mdash; <a href="' + escapeHtml(url) + '" target="_blank" rel="noopener">' + label + '</a>';
}"""
assert src.count(old_helper) == 1, f"helper anchor count {src.count(old_helper)}"
src = src.replace(old_helper, new_helper)

# 2. openArtist song list: use the helper.
old_artist = """  var songList = a.songs.map(function(s){
    return '<p>' + escapeHtml(displaySongTitle(s.song_title)) + (s.stream_url ? ' &mdash; <a href="' + escapeHtml(s.stream_url) + '" target="_blank" rel="noopener">Listen</a>' : '') + '</p>';
  }).join('');"""
new_artist = """  var songList = a.songs.map(function(s){
    return '<p>' + escapeHtml(displaySongTitle(s.song_title)) + songLinkHtml(s) + '</p>';
  }).join('');"""
assert src.count(old_artist) == 1, f"openArtist anchor count {src.count(old_artist)}"
src = src.replace(old_artist, new_artist)

# 3. loadSelectedSongs list: same helper, keeping the .btn styling.
old_sel = """    return '<div style="padding:10px 0;border-top:1px solid var(--border)"><strong>' + escapeHtml(displaySongTitle(s.song_title)) + '</strong> &mdash; ' + escapeHtml(s.artist_name) + '<br><a class="btn" href="' + escapeHtml(s.stream_url) + '" target="_blank" rel="noopener">Listen</a></div>';"""
new_sel = """    var sl = songLinkHtml(s);
    var slBtn = sl ? sl.replace(' &mdash; <a href=', '<a class="btn" href=').replace('>Listen<', '>Listen<').replace('>Watch Video<', '>Watch Video<') : '';
    return '<div style="padding:10px 0;border-top:1px solid var(--border)"><strong>' + escapeHtml(displaySongTitle(s.song_title)) + '</strong> &mdash; ' + escapeHtml(s.artist_name) + '<br>' + slBtn + '</div>';"""
assert src.count(old_sel) == 1, f"loadSelectedSongs anchor count {src.count(old_sel)}"
src = src.replace(old_sel, new_sel)

io.open(P, "w", encoding="utf-8").write(src)
print("OK: helper + openArtist + loadSelectedSongs updated")
