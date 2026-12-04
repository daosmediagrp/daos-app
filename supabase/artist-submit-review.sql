-- ============================================================================
-- DAOS app — Artist "submit to be placed" for Top Artists rankings
-- Project: daos-app (Supabase) — https://supabase.com/dashboard/project/hsgbmrtpwnyqkmfnveaz
--
-- HOW TO RUN (Jake — in the Supabase dashboard, NOT in the site):
--   Supabase dashboard > SQL Editor > New query > paste this WHOLE file
--   and click Run. Idempotent (safe to re-run). Run AFTER
--   paid-submissions.sql (which creates song_submissions).
--
-- WHAT THIS DOES
--   The Rankings tab has a "Submit to be placed in Top Artists" form
--   (artist name, bio, genre, song title, streaming link, photo).
--   Submissions land in song_submissions with status 'pending'.
--   Until this file runs, the form shows "Artist submissions open as
--   soon as the DAOS update lands" and saves nothing.
--
-- APPROVAL (manual, dashboard):
--   Table Editor > song_submissions > open the 'pending' row > set
--   status to 'selected' > Save. The artist then appears in Top
--   Artists (the board reads status = 'selected'). Set 'rejected'
--   to decline. The paid $5 Add Your Song flow is unchanged.
-- ============================================================================

-- New profile fields for ranking submissions.
alter table public.song_submissions
  add column if not exists bio text check (bio is null or char_length(bio) <= 2000);
alter table public.song_submissions
  add column if not exists genre text check (genre is null or char_length(genre) <= 100);
alter table public.song_submissions
  add column if not exists photo_url text check (photo_url is null or char_length(photo_url) <= 1000);

-- Allow the new 'pending' status alongside the existing flow
-- (submitted -> selected/rejected for the $5 flow stays as-is).
alter table public.song_submissions
  drop constraint if exists song_submissions_status_check;
alter table public.song_submissions
  add constraint song_submissions_status_check
  check (status in ('submitted', 'pending', 'selected', 'rejected'));

-- RLS: signed-in users submit their own song as 'submitted' ($5 flow)
-- or 'pending' (rankings placement form). Mirrors the existing policy
-- from paid-submissions.sql, widened to both review statuses.
drop policy if exists "Members can submit their own song" on public.song_submissions;
create policy "Members can submit their own song"
  on public.song_submissions for insert
  with check (auth.uid() = user_id and status in ('submitted', 'pending'));

-- RLS: owners edit their own submission while it is still awaiting
-- review ('submitted' or 'pending'). Status changes themselves stay
-- blocked by the song_submissions_status_guard trigger, so members
-- can never place themselves — approval is dashboard-only.
drop policy if exists "Owners can edit their own submitted song" on public.song_submissions;
create policy "Owners can edit their own submitted song"
  on public.song_submissions for update
  using (auth.uid() = user_id and status in ('submitted', 'pending'))
  with check (auth.uid() = user_id and status in ('submitted', 'pending'));

-- Existing read policies already cover this flow:
--   "Anyone can read selected songs"        -> placed artists are public
--   "Owners can read their own song submissions" -> members see their
--      own pending/selected/rejected status in the form.

-- Sanity check (optional, run separately after submitting a test artist):
--   select artist_name, song_title, genre, status, created_at
--   from public.song_submissions
--   where status = 'pending' order by created_at desc;
