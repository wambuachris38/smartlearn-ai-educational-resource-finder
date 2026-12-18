-- Run this script in Supabase SQL Editor.
-- Student and teacher accounts self-register; there is no approval workflow.
create table if not exists public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  email text,
  full_name text,
  role text not null check (role in ('student','teacher','admin')),
  grade text,
  created_at timestamptz not null default now()
);

alter table public.profiles enable row level security;

create or replace function public.handle_new_user()
returns trigger
language plpgsql
security definer
set search_path = ''
as $$
declare
  requested_role text;
begin
  requested_role := coalesce(new.raw_user_meta_data ->> 'role', 'student');
  if requested_role not in ('student', 'teacher') then
    requested_role := 'student';
  end if;
  insert into public.profiles (id, email, full_name, role, grade)
  values (
    new.id,
    new.email,
    new.raw_user_meta_data ->> 'full_name',
    requested_role,
    new.raw_user_meta_data ->> 'grade'
  );
  return new;
end;
$$;

drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created
after insert on auth.users
for each row execute procedure public.handle_new_user();

drop policy if exists "Users can read own profile" on public.profiles;
create policy "Users can read own profile"
on public.profiles for select
to authenticated
using (auth.uid() = id);

-- Users can update only their own display name and grade, never their role or email.
grant select on public.profiles to authenticated;
grant update (full_name, grade) on public.profiles to authenticated;
drop policy if exists "Users can update own basic profile" on public.profiles;
create policy "Users can update own basic profile"
on public.profiles for update
to authenticated
using (auth.uid() = id)
with check (auth.uid() = id);
