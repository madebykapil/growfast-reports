-- A workspace must always keep at least one active admin.
create or replace function public.report_members_guard() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if tg_op = 'UPDATE' and old.role = 'admin' and old.active
     and (new.role <> 'admin' or not new.active)
     and not exists (select 1 from public.report_members m
                     where m.workspace_id = old.workspace_id and m.id <> old.id and m.role = 'admin' and m.active) then
    raise exception 'Keep at least one admin in this workspace. Make someone else admin first.';
  end if;
  if coalesce(auth.role(),'') = 'service_role' then return new; end if;
  if tg_op = 'INSERT' then new.auth_user_id := null; new.failed_attempts := 0; new.locked_until := null; return new; end if;
  if new.auth_user_id is distinct from old.auth_user_id or new.failed_attempts <> old.failed_attempts or new.locked_until is distinct from old.locked_until or new.workspace_id <> old.workspace_id then
    raise exception 'That change is not allowed';
  end if;
  return new;
end $$;
revoke execute on function public.report_members_guard() from public, anon, authenticated;
