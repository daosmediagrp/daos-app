-- Add 3 martial artists to the Top Martial Artists board (Jake, Dec 2, 2026):
-- Kwamie Bland, Carl Matthews, Daniel Josephs.
-- Run in Supabase SQL Editor. Idempotent: safe to re-run.

insert into public.fighter_profiles
  (user_id, slug, display_name, style_rank, bio, photo_url, status, needs_review, is_seeded, votes_count)
values
  (null, 'kwamie-bland', 'Kwamie Bland', 'Martial Artist',
   'Martial Artist. Full bio coming soon — cast your vote and put him on top.',
   null, 'live', false, true, 0),
  (null, 'carl-matthews', 'Carl Matthews', 'Martial Artist',
   'Martial Artist. Full bio coming soon — cast your vote and put him on top.',
   null, 'live', false, true, 0),
  (null, 'daniel-josephs', 'Daniel Josephs', 'Martial Artist',
   'Martial Artist. Full bio coming soon — cast your vote and put him on top.',
   null, 'live', false, true, 0)
on conflict (slug) do nothing;

-- Verify
select slug, display_name, status, votes_count
from public.fighter_profiles
where slug in ('kwamie-bland', 'carl-matthews', 'daniel-josephs');
