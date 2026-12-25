-- TRINETRA 2.0 schema draft. NOT YET APPLIED.
-- Create a proper Supabase migration with:
--   supabase migration new trinetra_foundation
-- Review this file, then copy its SQL into the generated migration.

create table if not exists public.devices (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references auth.users(id) on delete cascade,
    device_key text not null,
    display_name text not null check (char_length(display_name) between 1 and 100),
    platform text not null default 'windows' check (platform = 'windows'),
    agent_version text,
    status text not null default 'offline' check (status in ('online', 'offline', 'revoked')),
    last_seen_at timestamptz,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now(),
    unique (user_id, device_key),
    unique (id, user_id)
);

create table if not exists public.commands (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references auth.users(id) on delete cascade,
    device_id uuid not null,
    action text not null check (action in (
        'system.status', 'system.screenshot', 'files.list', 'files.upload',
        'files.download', 'process.list', 'recording.start', 'recording.stop',
        'power.schedule_shutdown', 'power.schedule_hibernate', 'power.cancel'
    )),
    parameters jsonb not null default '{}'::jsonb,
    status text not null default 'queued' check (status in ('queued', 'running', 'succeeded', 'failed', 'cancelled')),
    result jsonb,
    requested_at timestamptz not null default now(),
    completed_at timestamptz,
    foreign key (device_id, user_id) references public.devices(id, user_id) on delete cascade
);

create table if not exists public.transfers (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references auth.users(id) on delete cascade,
    device_id uuid,
    direction text not null check (direction in ('to_device', 'from_device')),
    status text not null default 'pending' check (status in ('pending', 'transferring', 'completed', 'failed', 'cancelled')),
    object_path text not null,
    original_filename text not null,
    size_bytes bigint check (size_bytes is null or size_bytes >= 0),
    created_at timestamptz not null default now(),
    completed_at timestamptz,
    foreign key (device_id, user_id) references public.devices(id, user_id) on delete cascade
);

create table if not exists public.telegram_links (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null unique references auth.users(id) on delete cascade,
    telegram_user_id bigint not null unique,
    linked_at timestamptz not null default now(),
    verified_at timestamptz
);

create table if not exists public.activity_logs (
    id bigint generated always as identity primary key,
    user_id uuid not null references auth.users(id) on delete cascade,
    device_id uuid,
    event_type text not null check (char_length(event_type) between 1 and 80),
    summary text not null check (char_length(summary) <= 500),
    metadata jsonb not null default '{}'::jsonb,
    created_at timestamptz not null default now(),
    foreign key (device_id, user_id) references public.devices(id, user_id) on delete cascade
);

create index if not exists devices_user_id_idx on public.devices(user_id);
create index if not exists commands_owner_status_idx on public.commands(user_id, status, requested_at desc);
create index if not exists transfers_owner_created_idx on public.transfers(user_id, created_at desc);
create index if not exists activity_owner_created_idx on public.activity_logs(user_id, created_at desc);

alter table public.devices enable row level security;
alter table public.commands enable row level security;
alter table public.transfers enable row level security;
alter table public.telegram_links enable row level security;
alter table public.activity_logs enable row level security;

revoke all on public.devices, public.commands, public.transfers, public.telegram_links, public.activity_logs from anon, authenticated;
grant select, insert, update, delete on public.devices to authenticated;
grant select, insert on public.commands to authenticated;
grant select, insert, update, delete on public.transfers to authenticated;
grant select, insert, update, delete on public.telegram_links to authenticated;
grant select on public.activity_logs to authenticated;
grant usage, select on sequence public.activity_logs_id_seq to authenticated;

create policy "device_owner_select" on public.devices for select to authenticated
using ((select auth.uid()) = user_id);
create policy "device_owner_insert" on public.devices for insert to authenticated
with check ((select auth.uid()) = user_id);
create policy "device_owner_update" on public.devices for update to authenticated
using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
create policy "device_owner_delete" on public.devices for delete to authenticated
using ((select auth.uid()) = user_id);

create policy "command_owner_select" on public.commands for select to authenticated
using ((select auth.uid()) = user_id);
create policy "command_owner_insert" on public.commands for insert to authenticated
with check ((select auth.uid()) = user_id);

create policy "transfer_owner_select" on public.transfers for select to authenticated
using ((select auth.uid()) = user_id);
create policy "transfer_owner_insert" on public.transfers for insert to authenticated
with check ((select auth.uid()) = user_id);
create policy "transfer_owner_update" on public.transfers for update to authenticated
using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
create policy "transfer_owner_delete" on public.transfers for delete to authenticated
using ((select auth.uid()) = user_id);

create policy "telegram_owner_select" on public.telegram_links for select to authenticated
using ((select auth.uid()) = user_id);
create policy "telegram_owner_insert" on public.telegram_links for insert to authenticated
with check ((select auth.uid()) = user_id);
create policy "telegram_owner_update" on public.telegram_links for update to authenticated
using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
create policy "telegram_owner_delete" on public.telegram_links for delete to authenticated
using ((select auth.uid()) = user_id);

create policy "activity_owner_select" on public.activity_logs for select to authenticated
using ((select auth.uid()) = user_id);
