-- DAOS blade persistence for "Show Muse your card" (Dec 4, 2026).
-- The aura + sword moment ships display-only: blade tier is
-- computed in the app from earned points (point_events) and
-- member_title, and the blade name is derived deterministically
-- from the member id. Run this file in the Supabase SQL Editor to
-- make issued blades permanent: the first time a member shows
-- Muse their card, issue_my_blade() stamps the blade onto their
-- profile; later shows can only upgrade the tier, never downgrade.
-- Additive only — safe to re-run. NOT run yet (Jake runs it).

alter table public.profiles
  add column if not exists blade_name text,
  add column if not exists blade_tier int not null default 0
    check (blade_tier between 0 and 3),
  add column if not exists blade_issued_at timestamptz;

-- Guard: blade fields are issued by the system, not self-assigned.
-- Direct profile edits keep their existing blade values; staff and
-- the SQL editor / service role (no auth.uid()) can always set
-- them, and issue_my_blade() below opts in via a local setting.
create or replace function public.guard_member_blade()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  if (new.blade_name is distinct from old.blade_name)
     or (new.blade_tier is distinct from old.blade_tier)
     or (new.blade_issued_at is distinct from old.blade_issued_at) then
    if auth.uid() is not null
       and coalesce(current_setting('app.blade_issue', true), '') <> 'on'
       and not exists (select 1 from public.profiles p
                       where p.id = auth.uid() and p.is_staff) then
      new.blade_name := old.blade_name;
      new.blade_tier := old.blade_tier;
      new.blade_issued_at := old.blade_issued_at;
    end if;
  end if;
  return new;
end $$;

drop trigger if exists trg_guard_member_blade on public.profiles;
create trigger trg_guard_member_blade
  before update on public.profiles
  for each row execute function public.guard_member_blade();

-- Issue (or upgrade) the caller's blade. Tier mirrors the app:
-- points tier from earned point_events (100 / 500 / 5,000 ladder),
-- title tier Owner=3, Partner/DAOS STAFF=2,
-- V.I.P/Representative First Class/Representative=1, else 0;
-- the blade tier is the higher of the two and never goes down.
-- p_name is the app's deterministic blade name for tier 2+.
create or replace function public.issue_my_blade(p_name text default null)
returns table (blade_name text, blade_tier int, blade_issued_at timestamptz)
language plpgsql
security definer
set search_path = public
as $$
declare
  v_uid uuid := auth.uid();
  v_earned int := 0;
  v_title text := 'Member';
  v_ptier int := 0;
  v_ttier int := 0;
  v_tier int := 0;
  v_cur_tier int := 0;
  v_cur_name text;
begin
  if v_uid is null then
    raise exception 'Log in to show Muse your card.';
  end if;

  select coalesce(sum(points), 0) into v_earned
    from public.point_events where user_id = v_uid;
  select member_title, blade_tier, blade_name
    into v_title, v_cur_tier, v_cur_name
    from public.profiles where id = v_uid;

  v_ptier := case when v_earned >= 5000 then 3
                  when v_earned >= 500 then 2
                  when v_earned >= 100 then 1
                  else 0 end;
  v_ttier := case v_title
               when 'Owner' then 3
               when 'Partner' then 2
               when 'DAOS STAFF' then 2
               when 'V.I.P' then 1
               when 'Representative First Class' then 1
               when 'Representative' then 1
               else 0 end;
  v_tier := greatest(v_ptier, v_ttier, coalesce(v_cur_tier, 0));

  perform set_config('app.blade_issue', 'on', true);
  update public.profiles
     set blade_tier = v_tier,
         blade_name = coalesce(v_cur_name, nullif(trim(coalesce(p_name, '')), '')),
         blade_issued_at = coalesce(blade_issued_at, now())
   where id = v_uid;

  return query
    select p.blade_name, p.blade_tier, p.blade_issued_at
      from public.profiles p where p.id = v_uid;
end $$;

revoke all on function public.issue_my_blade(text) from public;
grant execute on function public.issue_my_blade(text) to authenticated;
