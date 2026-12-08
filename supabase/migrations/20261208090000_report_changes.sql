-- Changes & impact: every task we ship for a project, scored benefit-first, with before/after on one KPI.
create table if not exists public.report_changes (
  id uuid primary key default gen_random_uuid(),
  client_id uuid not null references public.report_clients(id) on delete cascade,
  title text not null check (length(btrim(title)) between 1 and 160),
  service text not null check (service in ('cro','dev','seo','social','gads','meta')),
  kpi text not null check (kpi ~ '^[A-Za-z]{2,20}$'),
  expected text not null default '' check (length(expected) <= 600),
  impact smallint not null default 3 check (impact between 1 and 5),
  confidence smallint not null default 3 check (confidence between 1 and 5),
  effort smallint not null default 3 check (effort between 1 and 5),
  status text not null default 'idea' check (status in ('idea','planned','doing','live','measured','dropped')),
  owner text,
  live_date date,
  baseline numeric,
  result numeric,
  notes text not null default '' check (length(notes) <= 1000),
  created_by uuid,
  created_at timestamptz not null default now(),
  updated_by uuid,
  updated_at timestamptz not null default now()
);
create index if not exists report_changes_client on public.report_changes(client_id);
alter table public.report_changes enable row level security;

create or replace function public.report_changes_stamp() returns trigger
language plpgsql security definer set search_path = public as $$
declare ws uuid := public.client_ws(new.client_id);
begin
  new.updated_at := now(); new.updated_by := public.ws_person(ws);
  if tg_op = 'INSERT' then new.created_by := public.ws_person(ws); new.created_at := now();
  else new.created_by := old.created_by; new.created_at := old.created_at;
    if new.client_id <> old.client_id then raise exception 'A change cannot move to another project'; end if;
  end if;
  return new;
end $$;
revoke execute on function public.report_changes_stamp() from public, anon, authenticated;
drop trigger if exists report_changes_stamp on public.report_changes;
create trigger report_changes_stamp before insert or update on public.report_changes for each row execute function public.report_changes_stamp();

drop policy if exists rch_select on public.report_changes;
drop policy if exists rch_insert on public.report_changes;
drop policy if exists rch_update on public.report_changes;
drop policy if exists rch_delete on public.report_changes;
create policy rch_select on public.report_changes for select to authenticated using (public.ws_is_member(public.client_ws(client_id)));
create policy rch_insert on public.report_changes for insert to authenticated with check (public.can_edit_report_sheet(client_id, service));
create policy rch_update on public.report_changes for update to authenticated using (public.can_edit_report_sheet(client_id, service)) with check (public.can_edit_report_sheet(client_id, service));
create policy rch_delete on public.report_changes for delete to authenticated using (public.ws_is_admin(public.client_ws(client_id)) or created_by = public.ws_person(public.client_ws(client_id)));
grant select, insert, update, delete on public.report_changes to authenticated;
revoke all on public.report_changes from anon;
alter publication supabase_realtime add table public.report_changes;
