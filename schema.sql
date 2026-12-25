-- Run this whole file once in the Supabase SQL Editor.
create table public.lessons (
  id bigint generated always as identity primary key,
  q text not null check (char_length(q) between 1 and 120),
  a text not null check (char_length(a) between 1 and 300),
  approved boolean not null default false,
  created_at timestamptz not null default now()
);
create table public.ratings (
  id bigint generated always as identity primary key,
  q text not null check (char_length(q) between 1 and 300),
  reply text not null check (char_length(reply) between 1 and 1000),
  good boolean not null,
  created_at timestamptz not null default now()
);
create table public.admins (user_id uuid primary key);

create function public.is_admin() returns boolean
language sql security definer set search_path = '' stable as
$$ select exists (select 1 from public.admins where user_id = auth.uid()) $$;

alter table public.lessons enable row level security;
alter table public.ratings enable row level security;
alter table public.admins  enable row level security;

grant select, insert, update, delete on public.lessons, public.ratings to anon, authenticated;

-- Anyone: read approved lessons, suggest new (unapproved) ones, rate replies.
create policy "read approved" on public.lessons for select using (approved or public.is_admin());
create policy "suggest" on public.lessons for insert with check (not approved);
create policy "rate" on public.ratings for insert with check (true);
-- Only you: approve, delete, read ratings.
create policy "admin update" on public.lessons for update using (public.is_admin()) with check (public.is_admin());
create policy "admin delete" on public.lessons for delete using (public.is_admin());
create policy "admin read ratings" on public.ratings for select using (public.is_admin());
create policy "admin delete ratings" on public.ratings for delete using (public.is_admin());
