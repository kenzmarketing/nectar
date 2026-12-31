-- Nectar storage. Run this once in the Supabase SQL editor.
-- One table holds every person's log. Row level security means
-- each signed-in person can only ever see and change their own rows.

create table if not exists public.docs (
  user_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
  col text not null check (col in ('days', 'foods', 'settings')),
  id text not null,
  data jsonb not null,
  updated_at timestamptz not null default now(),
  primary key (user_id, col, id)
);

alter table public.docs enable row level security;

drop policy if exists "own rows select" on public.docs;
drop policy if exists "own rows insert" on public.docs;
drop policy if exists "own rows update" on public.docs;
drop policy if exists "own rows delete" on public.docs;

create policy "own rows select" on public.docs for select to authenticated using (user_id = (select auth.uid()));
create policy "own rows insert" on public.docs for insert to authenticated with check (user_id = (select auth.uid()));
create policy "own rows update" on public.docs for update to authenticated using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));
create policy "own rows delete" on public.docs for delete to authenticated using (user_id = (select auth.uid()));

grant select, insert, update, delete on public.docs to authenticated;
