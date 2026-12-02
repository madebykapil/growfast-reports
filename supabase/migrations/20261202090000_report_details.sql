-- Detailed client brief and monthly questions.
alter table public.report_clients
  add column if not exists brief jsonb not null default '{}'::jsonb;
alter table public.report_sheets
  add column if not exists answers jsonb not null default '{}'::jsonb;
alter table public.report_summaries
  add column if not exists answers jsonb not null default '{}'::jsonb;

do $$ begin
  alter table public.report_clients add constraint report_clients_brief_ok
    check (jsonb_typeof(brief) = 'object' and pg_column_size(brief) <= 60000);
exception when duplicate_object then null; end $$;
do $$ begin
  alter table public.report_sheets add constraint report_sheets_answers_ok
    check (jsonb_typeof(answers) = 'object' and pg_column_size(answers) <= 60000);
exception when duplicate_object then null; end $$;
do $$ begin
  alter table public.report_summaries add constraint report_summaries_answers_ok
    check (jsonb_typeof(answers) = 'object' and pg_column_size(answers) <= 30000);
exception when duplicate_object then null; end $$;
