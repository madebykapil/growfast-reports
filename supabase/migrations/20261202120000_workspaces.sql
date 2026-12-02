-- Multi-agency workspaces: each agency has its own clients, team, branding and domains.
-- The Growfast workspace keeps using GrowFast Teams people and PIN logins (teams_linked).
-- Other workspaces (e.g. WMI) keep their own people in report_members with their own PINs.

-- ---------- tables ----------
create table if not exists public.report_workspaces(
  id uuid primary key default gen_random_uuid(),
  slug text not null unique check (slug ~ '^[a-z0-9][a-z0-9-]{1,38}[a-z0-9]$'),
  name text not null check (length(trim(name)) between 1 and 80),
  logo text check (logo is null or length(logo) <= 200000),
  brand jsonb not null default '{"primary":"#5B4BFF","accent":"#FF9F1C"}'::jsonb check (jsonb_typeof(brand) = 'object' and pg_column_size(brand) <= 2000),
  domains text[] not null default '{}',
  domain_pending text check (domain_pending is null or domain_pending ~ '^[a-z0-9.-]{4,253}$'),
  due_day int not null default 5 check (due_day between 1 and 28),
  team jsonb not null default '{}'::jsonb check (jsonb_typeof(team) = 'object' and pg_column_size(team) <= 20000),
  teams_linked boolean not null default false,
  is_platform boolean not null default false,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create unique index if not exists report_workspaces_one_platform on public.report_workspaces((is_platform)) where is_platform;

create table if not exists public.report_members(
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references public.report_workspaces(id) on delete cascade,
  name text not null check (length(trim(name)) between 1 and 60),
  role text not null default 'member' check (role in ('admin','member')),
  active boolean not null default true,
  auth_user_id uuid unique,
  failed_attempts int not null default 0,
  locked_until timestamptz,
  created_at timestamptz not null default now()
);
create index if not exists report_members_ws on public.report_members(workspace_id);

-- ---------- Growfast workspace from the old settings ----------
insert into public.report_workspaces(slug, name, logo, due_day, team, domains, teams_linked, is_platform)
select 'growfast', coalesce(s.agency_name,'Growfast'), s.logo, coalesce(s.due_day,5), coalesce(s.team,'{}'::jsonb),
       array['reports.growfast.agency'], true, true
from public.report_settings s where s.id = 1
on conflict (slug) do nothing;
insert into public.report_workspaces(slug, name, domains, teams_linked, is_platform)
values ('growfast','Growfast',array['reports.growfast.agency'],true,true) on conflict (slug) do nothing;

alter table public.report_clients add column if not exists workspace_id uuid references public.report_workspaces(id) on delete cascade;
update public.report_clients set workspace_id = (select id from public.report_workspaces where slug='growfast') where workspace_id is null;
alter table public.report_clients alter column workspace_id set not null;
create index if not exists report_clients_ws on public.report_clients(workspace_id);

-- ---------- who am I in a workspace ----------
create or replace function public.ws_person(p_ws uuid) returns uuid
language sql stable security definer set search_path = public as $$
  select case when w.teams_linked then
    (select e.id from public.employees e where e.auth_user_id = auth.uid() and e.active limit 1)
  else
    (select m.id from public.report_members m where m.workspace_id = w.id and m.auth_user_id = auth.uid() and m.active limit 1)
  end
  from public.report_workspaces w where w.id = p_ws
$$;
create or replace function public.ws_role(p_ws uuid) returns text
language sql stable security definer set search_path = public as $$
  select case when w.teams_linked then
    (select e.role from public.employees e where e.auth_user_id = auth.uid() and e.active limit 1)
  else
    (select m.role from public.report_members m where m.workspace_id = w.id and m.auth_user_id = auth.uid() and m.active limit 1)
  end
  from public.report_workspaces w where w.id = p_ws
$$;
create or replace function public.ws_is_member(p_ws uuid) returns boolean
language sql stable security definer set search_path = public as $$ select public.ws_person(p_ws) is not null $$;
create or replace function public.ws_is_admin(p_ws uuid) returns boolean
language sql stable security definer set search_path = public as $$ select coalesce(public.ws_role(p_ws) = 'admin', false) $$;
create or replace function public.is_platform_admin() returns boolean
language sql stable security definer set search_path = public as $$
  select coalesce((select public.ws_is_admin(id) from public.report_workspaces where is_platform), false)
$$;
create or replace function public.client_ws(p_client uuid) returns uuid
language sql stable security definer set search_path = public as $$ select workspace_id from public.report_clients where id = p_client $$;

-- edit rights now follow the client's workspace
create or replace function public.can_edit_report_sheet(p_client uuid, p_service text) returns boolean
language sql stable security definer set search_path = public as $$
  select exists(
    select 1 from public.report_clients c
    where c.id = p_client and (
      public.ws_is_admin(c.workspace_id) or (
        not c.archived and p_service = any(c.services) and public.ws_person(c.workspace_id) is not null and
        (c.manager = public.ws_person(c.workspace_id) or c.assign->>p_service = public.ws_person(c.workspace_id)::text)
      )
    )
  )
$$;
create or replace function public.can_edit_report_summary(p_client uuid) returns boolean
language sql stable security definer set search_path = public as $$
  select exists(
    select 1 from public.report_clients c
    where c.id = p_client and (
      public.ws_is_admin(c.workspace_id) or
      (not c.archived and public.ws_person(c.workspace_id) is not null and c.manager = public.ws_person(c.workspace_id))
    )
  )
$$;

-- managers and assignees are now people of the client's workspace (no FK to employees)
alter table public.report_clients drop constraint if exists report_clients_manager_fkey;
alter table public.report_clients drop constraint if exists report_clients_created_by_fkey;
alter table public.report_clients alter column created_by drop default;
alter table public.report_sheets drop constraint if exists report_sheets_updated_by_fkey;
alter table public.report_summaries drop constraint if exists report_summaries_updated_by_fkey;

create or replace function public.report_stamp() returns trigger
language plpgsql security definer set search_path = public as $$
declare ws uuid;
begin
  new.updated_at := now();
  if tg_table_name in ('report_sheets','report_summaries') then
    ws := public.client_ws(new.client_id);
    new.updated_by := public.ws_person(ws);
  elsif tg_table_name = 'report_clients' and tg_op = 'INSERT' then
    new.created_by := public.ws_person(new.workspace_id);
  end if;
  return new;
end $$;
-- a client never moves to another workspace
create or replace function public.report_clients_guard() returns trigger
language plpgsql set search_path = public as $$
begin
  if tg_op = 'UPDATE' and new.workspace_id <> old.workspace_id then raise exception 'A client cannot move to another workspace'; end if;
  return new;
end $$;
drop trigger if exists report_clients_guard on public.report_clients;
create trigger report_clients_guard before update on public.report_clients for each row execute function public.report_clients_guard();

-- workspace admins may change branding, due day and team defaults; only the platform admin changes slug, domains and flags
create or replace function public.report_ws_guard() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  new.updated_at := now();
  if tg_op = 'UPDATE' and not public.is_platform_admin() and coalesce(auth.role(),'') <> 'service_role' then
    if new.slug <> old.slug or new.domains <> old.domains or new.teams_linked <> old.teams_linked or new.is_platform <> old.is_platform then
      raise exception 'Only the platform admin can change that';
    end if;
  end if;
  if new.domain_pending is not null then new.domain_pending := lower(new.domain_pending); end if;
  return new;
end $$;
drop trigger if exists report_ws_guard on public.report_workspaces;
create trigger report_ws_guard before update on public.report_workspaces for each row execute function public.report_ws_guard();

-- members: PIN fields are only changed by the login function
create or replace function public.report_members_guard() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if coalesce(auth.role(),'') = 'service_role' then return new; end if;
  if tg_op = 'INSERT' then new.auth_user_id := null; new.failed_attempts := 0; new.locked_until := null; return new; end if;
  if new.auth_user_id is distinct from old.auth_user_id or new.failed_attempts <> old.failed_attempts or new.locked_until is distinct from old.locked_until or new.workspace_id <> old.workspace_id then
    raise exception 'That change is not allowed';
  end if;
  return new;
end $$;
drop trigger if exists report_members_guard on public.report_members;
create trigger report_members_guard before insert or update on public.report_members for each row execute function public.report_members_guard();

-- ---------- RPCs ----------
-- public branding for the login screen: by ?ws= slug, else by domain, else the platform workspace
create or replace function public.workspace_by_host(p_host text, p_slug text default null)
returns table(id uuid, slug text, name text, logo text, brand jsonb, teams_linked boolean)
language sql stable security definer set search_path = public as $$
  select w.id, w.slug, w.name, w.logo, w.brand, w.teams_linked from public.report_workspaces w
  where w.id = case
    when nullif(trim(p_slug),'') is not null then (select x.id from public.report_workspaces x where x.slug = lower(trim(p_slug)))
    else coalesce((select x.id from public.report_workspaces x where lower(p_host) = any(x.domains) limit 1),
                  (select x.id from public.report_workspaces x where x.is_platform limit 1))
  end
$$;
-- names for the login screen of a non-Teams workspace
create or replace function public.report_directory(p_ws uuid)
returns table(id uuid, name text, claimed boolean)
language sql stable security definer set search_path = public as $$
  select m.id, m.name, m.auth_user_id is not null from public.report_members m
  join public.report_workspaces w on w.id = m.workspace_id and not w.teams_linked
  where m.workspace_id = p_ws and m.active order by lower(m.name)
$$;
-- teammates of a workspace (signed-in members only)
create or replace function public.report_team(p_ws uuid)
returns table(id uuid, name text, role text, claimed boolean)
language sql stable security definer set search_path = public as $$
  select e.id, e.name, e.role, e.auth_user_id is not null from public.employees e
  join public.report_workspaces w on w.id = p_ws and w.teams_linked
  where e.active and public.ws_is_member(p_ws)
  union all
  select m.id, m.name, m.role, m.auth_user_id is not null from public.report_members m
  join public.report_workspaces w on w.id = m.workspace_id and not w.teams_linked
  where m.workspace_id = p_ws and m.active and public.ws_is_member(p_ws)
  order by 2
$$;
-- platform admin: create an agency workspace with its first admin
create or replace function public.create_workspace(p_name text, p_slug text, p_admin text)
returns uuid language plpgsql security definer set search_path = public as $$
declare wid uuid;
begin
  if not public.is_platform_admin() then raise exception 'Only the platform admin can create workspaces'; end if;
  insert into public.report_workspaces(slug, name) values (lower(trim(p_slug)), trim(p_name)) returning id into wid;
  insert into public.report_members(workspace_id, name, role) values (wid, trim(p_admin), 'admin');
  return wid;
end $$;

-- ---------- row-level security ----------
alter table public.report_workspaces enable row level security;
alter table public.report_members enable row level security;

drop policy if exists rw_select on public.report_workspaces;
create policy rw_select on public.report_workspaces for select to authenticated using (public.ws_is_member(id) or (select public.is_platform_admin()));
drop policy if exists rw_update on public.report_workspaces;
create policy rw_update on public.report_workspaces for update to authenticated using (public.ws_is_admin(id) or (select public.is_platform_admin())) with check (public.ws_is_admin(id) or (select public.is_platform_admin()));
drop policy if exists rw_delete on public.report_workspaces;
create policy rw_delete on public.report_workspaces for delete to authenticated using ((select public.is_platform_admin()) and not is_platform);

drop policy if exists rm_select on public.report_members;
create policy rm_select on public.report_members for select to authenticated using (public.ws_is_member(workspace_id) or (select public.is_platform_admin()));
drop policy if exists rm_insert on public.report_members;
create policy rm_insert on public.report_members for insert to authenticated with check (public.ws_is_admin(workspace_id) or (select public.is_platform_admin()));
drop policy if exists rm_update on public.report_members;
create policy rm_update on public.report_members for update to authenticated using (public.ws_is_admin(workspace_id) or (select public.is_platform_admin())) with check (public.ws_is_admin(workspace_id) or (select public.is_platform_admin()));

drop policy if exists rc_select on public.report_clients;
drop policy if exists rc_insert on public.report_clients;
drop policy if exists rc_update on public.report_clients;
drop policy if exists rc_delete on public.report_clients;
create policy rc_select on public.report_clients for select to authenticated using (public.ws_is_member(workspace_id));
create policy rc_insert on public.report_clients for insert to authenticated with check (public.ws_is_admin(workspace_id));
create policy rc_update on public.report_clients for update to authenticated using (public.ws_is_admin(workspace_id)) with check (public.ws_is_admin(workspace_id));
create policy rc_delete on public.report_clients for delete to authenticated using (public.ws_is_admin(workspace_id));

drop policy if exists rsh_select on public.report_sheets;
drop policy if exists rsh_delete on public.report_sheets;
create policy rsh_select on public.report_sheets for select to authenticated using (public.ws_is_member(public.client_ws(client_id)));
create policy rsh_delete on public.report_sheets for delete to authenticated using (public.ws_is_admin(public.client_ws(client_id)));
drop policy if exists rsu_select on public.report_summaries;
drop policy if exists rsu_delete on public.report_summaries;
create policy rsu_select on public.report_summaries for select to authenticated using (public.ws_is_member(public.client_ws(client_id)));
create policy rsu_delete on public.report_summaries for delete to authenticated using (public.ws_is_admin(public.client_ws(client_id)));
-- (insert/update policies on sheets and summaries already call can_edit_*; those now follow the workspace)

-- the old single-agency settings table is no longer used by the app
drop policy if exists rs_update on public.report_settings;

-- ---------- grants ----------
revoke all on public.report_workspaces, public.report_members from anon;
grant select, insert, update, delete on public.report_workspaces, public.report_members to authenticated;
revoke execute on function public.ws_person(uuid), public.ws_role(uuid), public.ws_is_member(uuid), public.ws_is_admin(uuid),
  public.is_platform_admin(), public.client_ws(uuid), public.report_team(uuid), public.create_workspace(text,text,text),
  public.report_clients_guard(), public.report_ws_guard(), public.report_members_guard() from public, anon;
grant execute on function public.ws_person(uuid), public.ws_role(uuid), public.ws_is_member(uuid), public.ws_is_admin(uuid),
  public.is_platform_admin(), public.client_ws(uuid), public.report_team(uuid), public.create_workspace(text,text,text) to authenticated;
grant execute on function public.workspace_by_host(text,text), public.report_directory(uuid) to anon, authenticated;

do $$ begin
  begin alter publication supabase_realtime add table public.report_workspaces; exception when others then null; end;
  begin alter publication supabase_realtime add table public.report_members; exception when others then null; end;
end $$;

-- trigger functions never need to be called directly
revoke execute on function public.report_members_guard(), public.report_ws_guard(), public.report_clients_guard() from authenticated, public, anon;
