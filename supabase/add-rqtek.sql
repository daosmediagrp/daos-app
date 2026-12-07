-- Add R.Q.TEK to Top Artists — DAOS Party performer
-- Performed live at THE DAOS PARTY, Row House, Dec 5, 2026 (featured blog
-- post: "R.Q.TEK Performs Live at THE DAOS PARTY — Watch the Performance").
-- No released song on file; the stream link is his performance reel.
-- Run in Supabase SQL Editor (project hsgbmrtpwnyqkmfnveaz). Safe to re-run: guarded by NOT EXISTS.

insert into public.song_submissions (artist_name, song_title, stream_url, status)
select 'R.Q.TEK', 'DAOS Party — Dec 5', 'https://www.instagram.com/reel/DgndTFpop6V/', 'selected'
where not exists (
  select 1 from public.song_submissions
  where artist_name = 'R.Q.TEK' and status = 'selected'
);

-- Verify:
-- select artist_name, song_title, stream_url, status from public.song_submissions where artist_name = 'R.Q.TEK';
