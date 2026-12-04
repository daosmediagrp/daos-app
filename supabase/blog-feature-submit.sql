-- ============================================================================
-- DAOS app — Featured blog post submissions: $5 / 5-point paid lane
-- Project: daos-app (Supabase) — https://supabase.com/dashboard/project/hsgbmrtpwnyqkmfnveaz
--
-- HOW TO RUN (Jake — in the Supabase dashboard, NOT in the site):
--   Supabase dashboard > SQL Editor > New query > paste this WHOLE file
--   and click Run. Idempotent (safe to re-run). Run AFTER
--   paid-submissions.sql (which creates community_events and
--   song_submissions — this file mirrors that pattern).
--
-- WHAT THIS CREATES
--   blog_submissions : one row per paid "Get a featured blog post"
--     submission from the Blog tab form. type is 'event', 'show',
--     'song', or 'album' (what the member is promoting). status flow:
--       submitted -> live   (or rejected)
--     A submission is under DAOS review while 'submitted' — nothing
--     goes live until Jake approves it. Until this file runs, the
--     form shows "Featured blog posts open as soon as the DAOS update
--     lands" and saves nothing.
--   payer_email / payment_ref : who paid and how. Points payments are
--     recorded as payment_ref = 'points-5'. For $5 checkout payments
--     (Shopify product "DAOS — Featured Blog Post ($5)"), Jake matches
--     payer_email against the Shopify order when approving.
--
-- APPROVAL (no admin login is built):
--   Jake approves in the dashboard: Table Editor > blog_submissions >
--   open the row > set status to 'live' (or 'rejected') > Save.
--   Approved posts are then written up for the DAOS blog.
--
-- SECURITY NOTES
--   - Never paste the service_role key anywhere in the site code or GitHub.
--     The site uses only the public anon key; RLS does the protecting.
--   - App users CANNOT change their own submission status: a trigger blocks
--     status changes from the anon/authenticated roles. Jake changes status
--     from the dashboard (postgres role), which the trigger allows.
--   - Owners can only edit their own submission while it is still
--     'submitted' (the RLS update policy enforces this).
-- ============================================================================

-- --------------------------------------------------------------------------
-- Table
-- --------------------------------------------------------------------------
create table if not exists public.blog_submissions (
  id uuid primary key default gen_random_uuid(),
  user_id uuid references auth.users (id) on delete set null,
  name text not null check (char_length(name) between 1 and 100),
  type text not null
    check (type in ('event', 'show', 'song', 'album')),
  title text not null check (char_length(title) between 1 and 100),
  description text not null default '' check (char_length(description) <= 2000),
  link text check (link is null or char_length(link) <= 1000),
  status text not null default 'submitted'
    check (status in ('submitted', 'live', 'rejected')),
  payer_email text check (payer_email is null or char_length(payer_email) between 3 and 254),
  payment_ref text check (payment_ref is null or char_length(payment_ref) <= 200),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create index if not exists blog_submissions_status_created_idx
  on public.blog_submissions (status, created_at desc);

-- Keep updated_at fresh on every edit. (Also defined in
-- paid-submissions.sql; create or replace keeps this file standalone.)
create or replace function public.set_updated_at()
returns trigger language plpgsql as $$
begin
  new.updated_at = now();
  return new;
end;
$$;
drop trigger if exists blog_submissions_updated_at on public.blog_submissions;
create trigger blog_submissions_updated_at
  before update on public.blog_submissions
  for each row execute function public.set_updated_at();

-- --------------------------------------------------------------------------
-- Guard rails (triggers)
-- --------------------------------------------------------------------------
-- App users may never change a submission's status themselves.
-- The dashboard (postgres role) is exempt, so Jake can still approve.
create or replace function public.block_blog_status_change()
returns trigger language plpgsql as $$
begin
  if current_user in ('anon', 'authenticated')
     and new.status is distinct from old.status then
    raise exception 'Blog submission status can only be changed by DAOS (approval in the dashboard).';
  end if;
  return new;
end;
$$;
drop trigger if exists blog_submissions_status_guard on public.blog_submissions;
create trigger blog_submissions_status_guard
  before update on public.blog_submissions
  for each row execute function public.block_blog_status_change();

-- --------------------------------------------------------------------------
-- Row Level Security
-- --------------------------------------------------------------------------
alter table public.blog_submissions enable row level security;

-- blog_submissions: public reads LIVE (approved) submissions only.
drop policy if exists "Anyone can read live blog submissions" on public.blog_submissions;
create policy "Anyone can read live blog submissions"
  on public.blog_submissions for select
  using (status = 'live');

-- blog_submissions: signed-in users can also read their OWN submissions,
-- whatever the status (so they can see Submitted / Live / Rejected).
drop policy if exists "Owners can read their own blog submissions" on public.blog_submissions;
create policy "Owners can read their own blog submissions"
  on public.blog_submissions for select
  using (auth.uid() = user_id);

-- blog_submissions: signed-in users submit their own post, always 'submitted'.
drop policy if exists "Members can submit their own blog post" on public.blog_submissions;
create policy "Members can submit their own blog post"
  on public.blog_submissions for insert
  with check (auth.uid() = user_id and status = 'submitted');

-- blog_submissions: owners edit only their own submission while it is still
-- 'submitted'. (Status changes are blocked by the trigger above.)
drop policy if exists "Owners can edit their own submitted blog post" on public.blog_submissions;
create policy "Owners can edit their own submitted blog post"
  on public.blog_submissions for update
  using (auth.uid() = user_id and status = 'submitted')
  with check (auth.uid() = user_id and status = 'submitted');

-- blog_submissions: nobody deletes submissions from the app.
-- (No DELETE policy: deletes are dashboard-only, if ever.)

-- ============================================================================
-- Done. Sanity check (run separately if you want to verify):
--   select count(*) from public.blog_submissions;
-- ============================================================================
