-- Add R.Q. Tek to Top Artists — added Dec 6, 2026 at Jake's word
-- NYC rapper / spoken word artist (Amir Idris). Latest single: "Fdr Drive (Knicks in 5)" (Jul 2026).
-- Song link: Shazam artist page (verified Dec 6, 2026).
-- Run in Supabase SQL Editor (project hsgbmrtpwnyqkmfnveaz). Safe to re-run: guarded by NOT EXISTS.

insert into public.song_submissions (artist_name, song_title, stream_url, status)
select 'R.Q. Tek', 'Fdr Drive (Knicks in 5)', 'https://www.shazam.com/artist/rqtek/945423398', 'selected'
where not exists (
  select 1 from public.song_submissions
  where artist_name = 'R.Q. Tek' and status = 'selected'
);

-- Verify:
-- select artist_name, song_title, stream_url, status from public.song_submissions where artist_name = 'R.Q. Tek';
