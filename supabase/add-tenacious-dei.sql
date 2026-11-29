-- Add Tenacious DEI to Top Artists — DAOS Party performer
-- Application received Nov 29, 2026 (daos@ inbox): r.deymi@gmail.com, 6468216489
-- Hip hop and soul duo / single artist. Links: Instagram.com/tenacious_d31
-- Run in Supabase SQL Editor (project hsgbmrtpwnyqkmfnveaz). Safe to re-run: guarded by NOT EXISTS.

insert into public.song_submissions (artist_name, song_title, stream_url, status, payer_email)
select 'Tenacious DEI', 'DAOS Party — Dec 5', 'https://www.instagram.com/tenacious_d31', 'selected', 'r.deymi@gmail.com'
where not exists (
  select 1 from public.song_submissions
  where artist_name = 'Tenacious DEI' and status = 'selected'
);

-- Verify:
-- select artist_name, song_title, stream_url, status from public.song_submissions where artist_name = 'Tenacious DEI';
