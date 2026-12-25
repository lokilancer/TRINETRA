-- TRINETRA 2.0 authentication and one-time pairing.
-- Apply only after reviewing on a dedicated Supabase project.
create table if not exists public.pairing_sessions (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references auth.users(id) on delete cascade,
    code_hash text not null unique check (char_length(code_hash) = 64),
    device_name text not null check (char_length(device_name) between 1 and 100),
    expires_at timestamptz not null,
    consumed_at timestamptz,
    created_at timestamptz not null default now()
);
create index if not exists pairing_sessions_expiry_idx on public.pairing_sessions(expires_at);
alter table public.pairing_sessions enable row level security;
revoke all on public.pairing_sessions from anon, authenticated;
grant all on public.pairing_sessions to service_role;

alter table public.devices add column if not exists agent_token_hash text unique;
alter table public.devices add column if not exists revoked_at timestamptz;
create index if not exists devices_agent_token_hash_idx on public.devices(agent_token_hash) where agent_token_hash is not null;

-- Do not expose device credential hashes through the browser Data API.
revoke all on public.devices from authenticated;
grant select (id, user_id, device_key, display_name, platform, agent_version, status, last_seen_at, created_at, updated_at)
on public.devices to authenticated;
grant update (display_name) on public.devices to authenticated;

create or replace function public.consume_pairing_code(
    p_code_hash text, p_device_key text, p_display_name text, p_agent_token_hash text
) returns jsonb
language plpgsql security definer set search_path = ''
as $$
declare
    pairing public.pairing_sessions%rowtype;
    new_id uuid;
begin
    select * into pairing from public.pairing_sessions
    where code_hash = p_code_hash and consumed_at is null and expires_at > now()
    for update;
    if not found then raise exception 'invalid_or_expired_pairing_code'; end if;

    update public.pairing_sessions set consumed_at = now()
    where id = pairing.id and consumed_at is null;
    if not found then raise exception 'pairing_code_already_used'; end if;

    insert into public.devices (user_id, device_key, display_name, platform, agent_token_hash, status)
    values (pairing.user_id, p_device_key, p_display_name, 'windows', p_agent_token_hash, 'offline')
    returning id into new_id;
    return jsonb_build_object('device_id', new_id, 'display_name', p_display_name);
end;
$$;
revoke all on function public.consume_pairing_code(text, text, text, text) from public, anon, authenticated;
grant execute on function public.consume_pairing_code(text, text, text, text) to service_role;
