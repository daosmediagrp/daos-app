-- Bizzy Bee — DAOS Party Performance (added Dec 11, 2026 at Jake's word)
-- Replaces the 'DAOS Party — Dec 5' placeholder on Bizzy Bee's Top Artists
-- vote page with the DAOS Party performance video.
-- Run in Supabase SQL Editor (project hsgbmrtpwnyqkmfnveaz).
-- Safe to re-run: only touches the one selected Bizzy Bee placeholder row.

update public.song_submissions
set song_title = 'DAOS Party Performance',
    stream_url = 'https://youtu.be/Q_2J_Mnw1ms'
where artist_name = 'Bizzy Bee'
  and status = 'selected'
  and song_title = 'DAOS Party — Dec 5';

-- Verify:
-- select artist_name, song_title, stream_url, status
-- from public.song_submissions where artist_name = 'Bizzy Bee';
