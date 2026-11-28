-- =====================================================================
-- PIXELENGINEERING job board: Supabase setup
-- Paste this whole file into Supabase → SQL Editor → New query → Run.
-- Safe to run once on a fresh project.
-- =====================================================================

-- Who counts as the owner (the only account that can moderate).
create or replace function public.is_owner()
returns boolean language sql stable as $$
  select lower(coalesce(auth.jwt() ->> 'email', '')) = 'officialpixelengineering@gmail.com'
     and coalesce((auth.jwt() ->> 'is_anonymous')::boolean, false) = false
$$;

-- ---------- tables ----------
create table if not exists public.ideas (
  id          uuid primary key default gen_random_uuid(),
  text        text not null check (char_length(text) between 3 and 140),
  field       text not null default 'other'
              check (field in ('mech','auto','aero','nuke','civil','code','other')),
  status      text not null default 'live' check (status in ('live','done')),
  video       text check (video is null or video = '' or video like 'https://%'),
  final_bolts int,
  created_at  timestamptz not null default now()
);

create table if not exists public.votes (
  user_id    uuid not null default auth.uid() references auth.users(id) on delete cascade,
  idea_id    uuid not null references public.ideas(id) on delete cascade,
  created_at timestamptz not null default now(),
  primary key (user_id, idea_id)
);

create table if not exists public.pitches (
  id         uuid primary key default gen_random_uuid(),
  user_id    uuid not null default auth.uid() references auth.users(id) on delete cascade,
  text       text not null check (char_length(text) between 8 and 140),
  field      text not null default 'other'
             check (field in ('mech','auto','aero','nuke','civil','code','other')),
  created_at timestamptz not null default now()
);

-- ---------- API access (needed if "grant API access automatically" was off) ----------
grant usage on schema public to anon, authenticated;
grant select on public.ideas to anon, authenticated;
grant insert, update, delete on public.ideas to authenticated;
grant select, insert, delete on public.votes to authenticated;
grant select, insert, delete on public.pitches to authenticated;
grant execute on function public.is_owner() to anon, authenticated;

-- ---------- row level security ----------
alter table public.ideas   enable row level security;
alter table public.votes   enable row level security;
alter table public.pitches enable row level security;

-- Ideas: everyone reads, only the owner changes.
create policy "ideas are public" on public.ideas
  for select to anon, authenticated using (true);
create policy "owner manages ideas" on public.ideas
  for all to authenticated using (public.is_owner()) with check (public.is_owner());

-- Votes: each visitor sees and changes only their own bolts, and only on live jobs.
create policy "read own votes" on public.votes
  for select to authenticated using (user_id = auth.uid());
create policy "cast own votes" on public.votes
  for insert to authenticated
  with check (user_id = auth.uid()
              and exists (select 1 from public.ideas i where i.id = idea_id and i.status = 'live'));
create policy "remove own votes" on public.votes
  for delete to authenticated using (user_id = auth.uid());

-- Pitches: anyone signed in (anonymous included) can send one, without links; only the owner reads and clears them.
create policy "send own pitch" on public.pitches
  for insert to authenticated
  with check (user_id = auth.uid() and text !~* '(https?:|www\.)');
create policy "owner reads pitches" on public.pitches
  for select to authenticated using (public.is_owner());
create policy "owner clears pitches" on public.pitches
  for delete to authenticated using (public.is_owner());

-- ---------- limits ----------
-- Max 3 bolts per visitor.
create or replace function public.limit_votes() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if (select count(*) from public.votes where user_id = new.user_id) >= 3 then
    raise exception 'out of bolts';
  end if;
  return new;
end $$;
drop trigger if exists votes_limit on public.votes;
create trigger votes_limit before insert on public.votes
  for each row execute function public.limit_votes();

-- Max 5 pitches per visitor per day.
create or replace function public.limit_pitches() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if (select count(*) from public.pitches
      where user_id = new.user_id and created_at > now() - interval '1 day') >= 5 then
    raise exception 'too many pitches today';
  end if;
  return new;
end $$;
drop trigger if exists pitches_limit on public.pitches;
create trigger pitches_limit before insert on public.pitches
  for each row execute function public.limit_pitches();

-- When a job is marked built: freeze its bolt count and hand the bolts back to voters.
create or replace function public.on_built() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if new.status = 'done' and old.status <> 'done' then
    new.final_bolts := (select count(*) from public.votes where idea_id = new.id);
    delete from public.votes where idea_id = new.id;
  end if;
  return new;
end $$;
drop trigger if exists ideas_built on public.ideas;
create trigger ideas_built before update on public.ideas
  for each row execute function public.on_built();

-- ---------- public tallies (counts only, never who voted) ----------
create or replace view public.idea_scores as
  select idea_id, count(*)::int as bolts from public.votes group by idea_id;
grant select on public.idea_scores to anon, authenticated;

-- ---------- starter jobs ----------
insert into public.ideas (text, field, created_at) values
  ('How does a clutch connect the engine to the wheels?', 'auto',  now() - interval '1 minute'),
  ('How does a jet engine actually make thrust?',         'aero',  now() - interval '2 minutes'),
  ('How does a nuclear reactor boil water?',              'nuke',  now() - interval '3 minutes'),
  ('Why do skyscrapers sway on purpose?',                 'civil', now() - interval '4 minutes'),
  ('How does a turbocharger recycle exhaust?',            'auto',  now() - interval '5 minutes'),
  ('How does a CPU add two numbers?',                     'code',  now() - interval '6 minutes');
