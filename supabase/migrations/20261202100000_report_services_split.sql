-- Six separate services: cro, dev, seo, social, gads (Google Ads), meta (Meta Ads).
alter table public.report_clients drop constraint if exists report_clients_services_check;
alter table public.report_clients alter column services set default '{}';
alter table public.report_clients add constraint report_clients_services_check
  check (services <@ array['cro','dev','seo','social','gads','meta']::text[]);
alter table public.report_sheets drop constraint if exists report_sheets_service_check;
alter table public.report_sheets add constraint report_sheets_service_check
  check (service in ('cro','dev','seo','social','gads','meta'));
