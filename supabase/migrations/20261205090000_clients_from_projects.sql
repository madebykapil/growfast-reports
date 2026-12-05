-- Clients in Reports come from Growfast Projects (projects.growfast.agency).
-- An agency workspace sees only the projects of its own client in Sales; the platform workspace sees all.
alter table public.report_workspaces add column if not exists sales_client_id uuid references public.sales_clients(id) on delete set null;
alter table public.report_clients add column if not exists project_id uuid references public.proj_projects(id) on delete set null;
create unique index if not exists report_clients_ws_project on public.report_clients(workspace_id, project_id) where project_id is not null;

-- only the platform admin may point a workspace at a Sales client
create or replace function public.report_ws_guard() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  new.updated_at := now();
  if tg_op = 'UPDATE' and not public.is_platform_admin() and coalesce(auth.role(),'') <> 'service_role' then
    if new.slug <> old.slug or new.domains <> old.domains or new.teams_linked <> old.teams_linked or new.is_platform <> old.is_platform
       or new.sales_client_id is distinct from old.sales_client_id then
      raise exception 'Only the platform admin can change that';
    end if;
  end if;
  if new.domain_pending is not null then new.domain_pending := lower(new.domain_pending); end if;
  return new;
end $$;

-- may this workspace use this project?
create or replace function public.ws_project_ok(p_ws uuid, p_project uuid) returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.proj_projects p join public.report_workspaces w on w.id = p_ws
                 where p.id = p_project and (w.is_platform or (w.sales_client_id is not null and p.sales_client_id = w.sales_client_id)))
$$;

-- projects a workspace member may pick from
create or replace function public.report_projects(p_ws uuid)
returns table(id uuid, name text, client text, sales_client_id uuid, status text, scope text, owner_name text, due_date date, report_client_id uuid)
language sql stable security definer set search_path = public as $$
  select p.id, p.name, p.client, p.sales_client_id, p.status, p.ours, p.owner_name, p.due_date,
         (select rc.id from public.report_clients rc where rc.workspace_id = p_ws and rc.project_id = p.id limit 1)
  from public.proj_projects p join public.report_workspaces w on w.id = p_ws
  where public.ws_is_member(p_ws)
    and (w.is_platform or (w.sales_client_id is not null and p.sales_client_id = w.sales_client_id))
  order by (p.status = 'Completed'), lower(p.name)
$$;

-- new clients must come from a project the workspace may use; links can only point to allowed projects
create or replace function public.report_clients_guard() returns trigger
language plpgsql set search_path = public as $$
begin
  if tg_op = 'UPDATE' and new.workspace_id <> old.workspace_id then raise exception 'A client cannot move to another workspace'; end if;
  if coalesce(auth.role(),'') <> 'service_role' then
    if tg_op = 'INSERT' and new.project_id is null then raise exception 'Pick the client''s project from Growfast Projects'; end if;
    if new.project_id is not null and (tg_op = 'INSERT' or new.project_id is distinct from old.project_id)
       and not public.ws_project_ok(new.workspace_id, new.project_id) then
      raise exception 'That project is not available in this workspace';
    end if;
    if tg_op = 'UPDATE' and old.project_id is not null and new.project_id is null then raise exception 'A client must stay linked to its project'; end if;
  end if;
  if new.project_id is not null then
    select p.sales_client_id into new.sales_client_id from public.proj_projects p where p.id = new.project_id;
  end if;
  return new;
end $$;

revoke execute on function public.report_projects(uuid), public.ws_project_ok(uuid, uuid) from public, anon;
grant execute on function public.report_projects(uuid), public.ws_project_ok(uuid, uuid) to authenticated;

-- link WMI to "We Make It" and existing clients to their projects (as service role, past the guards)
select set_config('request.jwt.claims','{"role":"service_role"}',true);
update public.report_workspaces w set sales_client_id = c.id from public.sales_clients c
 where w.slug = 'wmi' and lower(c.name) = 'we make it' and w.sales_client_id is null;
update public.report_clients rc set project_id = p.id from public.proj_projects p
 where rc.project_id is null and rc.workspace_id = (select id from public.report_workspaces where slug='growfast')
   and lower(regexp_replace(p.name,'[^a-z]','','gi')) in ('greenvitality','greenvitaltiy') and lower(rc.name) like 'green vital%';
