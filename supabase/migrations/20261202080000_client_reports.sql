-- Client reports (reports.growfast.agency): clients, monthly service sheets and report summaries.
-- Shares employees and logins with GrowFast Teams. Admins manage clients and settings;
-- each service sheet can be edited only by its responsible person, the client's account manager, or an admin.

-- ---------- tables ----------
create table if not exists public.report_settings(
  id int primary key default 1 check (id = 1),
  agency_name text not null default 'Growfast' check (length(agency_name) <= 80),
  logo text check (logo is null or length(logo) <= 200000),
  due_day int not null default 5 check (due_day between 1 and 28),
  updated_at timestamptz not null default now()
);
insert into public.report_settings(id) values (1) on conflict (id) do nothing;

create table if not exists public.report_clients(
  id uuid primary key default gen_random_uuid(),
  name text not null check (length(trim(name)) between 1 and 80),
  website text not null default '' check (length(website) <= 300),
  platform text not null default 'Shopify' check (platform in ('WordPress','Shopify','PrestaShop','Framer','Other')),
  currency text not null default 'INR' check (currency ~ '^[A-Z]{3}$'),
  model text not null default 'ecom' check (model in ('ecom','lead')),
  services text[] not null default '{cro,dev,seo,ads}' check (services <@ array['cro','dev','seo','ads']::text[]),
  assign jsonb not null default '{}'::jsonb,           -- {"cro": "<employee uuid>", ...}
  manager uuid references public.employees(id) on delete set null,
  archived boolean not null default false,
  created_by uuid references public.employees(id) on delete set null default public.my_employee_id(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.report_sheets(
  client_id uuid not null references public.report_clients(id) on delete cascade,
  month text not null check (month ~ '^\d{4}-(0[1-9]|1[0-2])$'),
  service text not null check (service in ('cro','dev','seo','ads')),
  metrics jsonb not null default '{}'::jsonb check (jsonb_typeof(metrics) = 'object'),
  notes text not null default '' check (length(notes) <= 5000),
  done boolean not null default false,
  updated_by uuid references public.employees(id) on delete set null,
  updated_at timestamptz not null default now(),
  primary key (client_id, month, service)
);
create index if not exists report_sheets_month on public.report_sheets(month);

create table if not exists public.report_summaries(
  client_id uuid not null references public.report_clients(id) on delete cascade,
  month text not null check (month ~ '^\d{4}-(0[1-9]|1[0-2])$'),
  highlights text not null default '' check (length(highlights) <= 5000),
  next_plan text not null default '' check (length(next_plan) <= 5000),
  status text not null default 'draft' check (status in ('draft','ready')),
  updated_by uuid references public.employees(id) on delete set null,
  updated_at timestamptz not null default now(),
  primary key (client_id, month)
);
create index if not exists report_summaries_month on public.report_summaries(month);

-- ---------- helpers ----------
create or replace function public.is_employee() returns boolean
language sql stable security definer set search_path = public as $$
  select public.my_employee_id() is not null
$$;

create or replace function public.can_edit_report_sheet(p_client uuid, p_service text) returns boolean
language sql stable security definer set search_path = public as $$
  select public.is_admin() or exists(
    select 1 from public.report_clients c
    where c.id = p_client and not c.archived and p_service = any(c.services)
      and public.my_employee_id() is not null
      and (c.manager = public.my_employee_id() or c.assign->>p_service = public.my_employee_id()::text)
  )
$$;

create or replace function public.can_edit_report_summary(p_client uuid) returns boolean
language sql stable security definer set search_path = public as $$
  select public.is_admin() or exists(
    select 1 from public.report_clients c
    where c.id = p_client and not c.archived and public.my_employee_id() is not null and c.manager = public.my_employee_id()
  )
$$;

-- names of active teammates, for assignment pickers (signed-in staff only)
create or replace function public.report_team()
returns table(id uuid, name text, role text)
language sql stable security definer set search_path = public as $$
  select e.id, e.name, e.role from public.employees e
  where e.active and public.is_employee() order by lower(e.name)
$$;

-- stamp who changed a row and when (cannot be faked from the browser)
create or replace function public.report_stamp() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  new.updated_at := now();
  if tg_table_name in ('report_sheets','report_summaries') then new.updated_by := public.my_employee_id(); end if;
  return new;
end $$;
drop trigger if exists report_clients_stamp on public.report_clients;
create trigger report_clients_stamp before insert or update on public.report_clients for each row execute function public.report_stamp();
drop trigger if exists report_sheets_stamp on public.report_sheets;
create trigger report_sheets_stamp before insert or update on public.report_sheets for each row execute function public.report_stamp();
drop trigger if exists report_summaries_stamp on public.report_summaries;
create trigger report_summaries_stamp before insert or update on public.report_summaries for each row execute function public.report_stamp();
drop trigger if exists report_settings_stamp on public.report_settings;
create trigger report_settings_stamp before update on public.report_settings for each row execute function public.report_stamp();

-- ---------- row-level security ----------
alter table public.report_settings enable row level security;
alter table public.report_clients enable row level security;
alter table public.report_sheets enable row level security;
alter table public.report_summaries enable row level security;

create policy rs_select on public.report_settings for select to authenticated using ((select public.is_employee()));
create policy rs_update on public.report_settings for update to authenticated using ((select public.is_admin())) with check ((select public.is_admin()));

create policy rc_select on public.report_clients for select to authenticated using ((select public.is_employee()));
create policy rc_insert on public.report_clients for insert to authenticated with check ((select public.is_admin()));
create policy rc_update on public.report_clients for update to authenticated using ((select public.is_admin())) with check ((select public.is_admin()));
create policy rc_delete on public.report_clients for delete to authenticated using ((select public.is_admin()));

create policy rsh_select on public.report_sheets for select to authenticated using ((select public.is_employee()));
create policy rsh_insert on public.report_sheets for insert to authenticated with check (public.can_edit_report_sheet(client_id, service));
create policy rsh_update on public.report_sheets for update to authenticated
  using (public.can_edit_report_sheet(client_id, service)) with check (public.can_edit_report_sheet(client_id, service));
create policy rsh_delete on public.report_sheets for delete to authenticated using ((select public.is_admin()));

create policy rsu_select on public.report_summaries for select to authenticated using ((select public.is_employee()));
create policy rsu_insert on public.report_summaries for insert to authenticated with check (public.can_edit_report_summary(client_id));
create policy rsu_update on public.report_summaries for update to authenticated
  using (public.can_edit_report_summary(client_id)) with check (public.can_edit_report_summary(client_id));
create policy rsu_delete on public.report_summaries for delete to authenticated using ((select public.is_admin()));

-- ---------- grants ----------
revoke all on public.report_settings, public.report_clients, public.report_sheets, public.report_summaries from anon;
grant select, insert, update, delete on public.report_settings, public.report_clients, public.report_sheets, public.report_summaries to authenticated;
revoke execute on function public.is_employee(), public.can_edit_report_sheet(uuid,text), public.can_edit_report_summary(uuid),
  public.report_team(), public.report_stamp() from public, anon;
grant execute on function public.is_employee(), public.can_edit_report_sheet(uuid,text), public.can_edit_report_summary(uuid),
  public.report_team() to authenticated;
revoke execute on function public.report_stamp() from authenticated;

-- live updates for the reports app
do $$ begin
  begin alter publication supabase_realtime add table public.report_clients; exception when others then null; end;
  begin alter publication supabase_realtime add table public.report_sheets; exception when others then null; end;
  begin alter publication supabase_realtime add table public.report_summaries; exception when others then null; end;
  begin alter publication supabase_realtime add table public.report_settings; exception when others then null; end;
end $$;
