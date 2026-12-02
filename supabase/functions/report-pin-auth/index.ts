// report-pin-auth: name + PIN login for agency workspaces that are NOT linked to GrowFast Teams.
// Actions: login (first login sets the PIN), change_pin, reset_pin (workspace admin or platform admin).
// Deployed with verify_jwt = false; admin actions check the caller's JWT themselves.
import { createClient } from "npm:@supabase/supabase-js@2";

const URL = Deno.env.get("SUPABASE_URL")!;
const SRK = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const ANON = Deno.env.get("SUPABASE_ANON_KEY")!;
const admin = createClient(URL, SRK, { auth: { persistSession: false, autoRefreshToken: false } });
const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const json = (b: unknown, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { ...cors, "Content-Type": "application/json" } });

let pepperCache: string | null = null;
async function pepper() {
  if (pepperCache) return pepperCache;
  const { data, error } = await admin.from("app_secrets").select("value").eq("key", "pin_pepper").single();
  if (error || !data) throw new Error("Server is not configured");
  return (pepperCache = data.value as string);
}
const emailFor = (id: string) => `m-${id}@pin.growfast.agency`;
const pwFor = async (pin: string) => `${pin}:${await pepper()}`;
const validPin = (p: unknown) => typeof p === "string" && /^\d{4,6}$/.test(p);
const MAX_TRIES = 5, LOCK_MIN = 15;
const sessionOut = (s: any) => ({ access_token: s.access_token, refresh_token: s.refresh_token });

async function signIn(id: string, pin: string) {
  const c = createClient(URL, ANON, { auth: { persistSession: false, autoRefreshToken: false } });
  return await c.auth.signInWithPassword({ email: emailFor(id), password: await pwFor(pin) });
}
async function claim(m: any, pin: string) {
  const { data, error } = await admin.auth.admin.createUser({
    email: emailFor(m.id), password: await pwFor(pin), email_confirm: true,
    app_metadata: { report_member_id: m.id, workspace_id: m.workspace_id },
  });
  if (error || !data.user) throw new Error("Couldn't set the PIN. Try again.");
  const { error: e2 } = await admin.from("report_members").update({ auth_user_id: data.user.id, failed_attempts: 0, locked_until: null }).eq("id", m.id).is("auth_user_id", null);
  if (e2) { await admin.auth.admin.deleteUser(data.user.id); throw new Error("Couldn't set the PIN. Try again."); }
}
// a client acting as the caller, so database rules decide what they may do
function asCaller(req: Request) {
  const auth = req.headers.get("Authorization") || "";
  return createClient(URL, ANON, { global: { headers: { Authorization: auth } }, auth: { persistSession: false, autoRefreshToken: false } });
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return json({ error: "Method not allowed" }, 405);
  try {
    const body = await req.json().catch(() => ({}));
    const action = body.action;

    if (action === "login") {
      if (!validPin(body.pin)) return json({ error: "PIN must be 4 to 6 digits" }, 400);
      const { data: m } = await admin.from("report_members").select("*").eq("id", String(body.member_id || "")).eq("active", true).maybeSingle();
      if (!m) return json({ error: "That name isn't on the team list" }, 404);
      if (m.locked_until && new Date(m.locked_until) > new Date()) {
        const mins = Math.ceil((new Date(m.locked_until).getTime() - Date.now()) / 60000);
        return json({ error: `Too many wrong tries. Try again in ${mins} min, or ask your admin to reset your PIN.` }, 423);
      }
      let first = false;
      if (!m.auth_user_id) { await claim(m, body.pin); first = true; }
      const { data, error } = await signIn(m.id, body.pin);
      if (error || !data.session) {
        const tries = (m.failed_attempts || 0) + 1;
        if (tries >= MAX_TRIES) {
          await admin.from("report_members").update({ failed_attempts: 0, locked_until: new Date(Date.now() + LOCK_MIN * 60000).toISOString() }).eq("id", m.id);
          return json({ error: `Wrong PIN. Locked for ${LOCK_MIN} minutes.` }, 423);
        }
        await admin.from("report_members").update({ failed_attempts: tries }).eq("id", m.id);
        return json({ error: `Wrong PIN. ${MAX_TRIES - tries} ${MAX_TRIES - tries === 1 ? "try" : "tries"} left.` }, 401);
      }
      if (m.failed_attempts || m.locked_until) await admin.from("report_members").update({ failed_attempts: 0, locked_until: null }).eq("id", m.id);
      return json({ session: sessionOut(data.session), first });
    }

    if (action === "change_pin") {
      const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
      const { data: u } = await admin.auth.getUser(jwt);
      if (!u?.user) return json({ error: "Sign in again" }, 401);
      const { data: m } = await admin.from("report_members").select("*").eq("auth_user_id", u.user.id).eq("active", true).maybeSingle();
      if (!m) return json({ error: "Sign in again" }, 401);
      if (!validPin(body.old_pin) || !validPin(body.new_pin)) return json({ error: "PIN must be 4 to 6 digits" }, 400);
      const { error } = await signIn(m.id, body.old_pin);
      if (error) return json({ error: "Your current PIN is wrong" }, 401);
      await admin.auth.admin.updateUserById(m.auth_user_id, { password: await pwFor(body.new_pin) });
      return json({ ok: true });
    }

    if (action === "reset_pin") {
      const { data: target } = await admin.from("report_members").select("*").eq("id", String(body.member_id || "")).maybeSingle();
      if (!target) return json({ error: "Person not found" }, 404);
      const me = asCaller(req);
      const [{ data: isWsAdmin }, { data: isPlat }] = await Promise.all([
        me.rpc("ws_is_admin", { p_ws: target.workspace_id }), me.rpc("is_platform_admin"),
      ]);
      if (!isWsAdmin && !isPlat) return json({ error: "Only an admin can do that" }, 403);
      if (target.auth_user_id) await admin.auth.admin.deleteUser(target.auth_user_id);
      await admin.from("report_members").update({ auth_user_id: null, failed_attempts: 0, locked_until: null }).eq("id", target.id);
      return json({ ok: true });
    }

    return json({ error: "Unknown action" }, 400);
  } catch (e) {
    return json({ error: (e as Error).message || "Something went wrong" }, 500);
  }
});
