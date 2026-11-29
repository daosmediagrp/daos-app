-- Add EMANGETALIFE to Top Artists — DAOS Party performer
-- Application received Nov 29, 2026 (daos@ inbox): itsemangetalife@gmail.com, 9292257534
-- Song: "Pretty Girls Don't Cry". Links: https://www.youtube.com/@emangetalife
-- Run in Supabase SQL Editor (project hsgbmrtpwnyqkmfnveaz). Safe to re-run: guarded by NOT EXISTS.

insert into public.song_submissions (artist_name, song_title, stream_url, status, payer_email)
select 'EMANGETALIFE', 'Pretty Girls Don''t Cry', 'https://www.youtube.com/@emangetalife', 'selected', 'itsemangetalife@gmail.com'
where not exists (
  select 1 from public.song_submissions
  where artist_name = 'EMANGETALIFE' and status = 'selected'
);

-- Verify:
-- select artist_name, song_title, stream_url, status from public.song_submissions where artist_name = 'EMANGETALIFE';
