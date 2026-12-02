-- Report roles (titles) and default people per service for new clients.
-- Shape: {"titles": {"<employee id>": "SEO"}, "defaults": {"seo": "<employee id>", "manager": "<employee id>"}}
alter table public.report_settings add column if not exists team jsonb not null default '{}'::jsonb;
do $$ begin
  alter table public.report_settings add constraint report_settings_team_ok check (jsonb_typeof(team) = 'object' and pg_column_size(team) <= 20000);
exception when duplicate_object then null; end $$;
