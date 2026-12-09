// report-pin-auth: name + PIN sign-in for agency workspaces that are NOT linked to Growfast Teams.
// Actions:
//   login_name  {workspace_id, name, pin, code?}  sign in by typed name (no public name list)
//   login       {member_id, pin, code?}           older screens that pick a name from a list
//   change_pin  (signed in)
//   make_code   {member_id}   workspace admin or platform admin: setup code for a first sign-in
//   reset_pin   {member_id}   workspace admin or platform admin: clears the PIN, returns a new code
// First sign-in needs a setup code, so nobody can claim a colleague's login by typing their name.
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
const MAX_TRIES = 5, LOCK_MIN = 15, CODE_DAYS = 7;
const sessionOut = (s: any) => ({ access_token: s.access_token, refresh_token: s.refresh_token });
const norm = (s: unknown) => String(s ?? "").normalize("NFKC").trim().replace(/\s+/g, " ").toLowerCase();

async function sha(s: string) {
  const b = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s));
  return [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, "0")).join("");
}
const codeHash = async (code: string) => sha(`code:${code}:${await pepper()}`);
function newCode() { const a = new Uint32Array(1); crypto.getRandomValues(a); return String(a[0] % 1000000).padStart(6, "0"); }
async function makeCode(subject: string, by: string) {
  const code = newCode();
  const expires_at = new Date(Date.now() + CODE_DAYS * 864e5).toISOString();
  const { error } = await admin.from("login_codes").upsert({ kind: "member", subject, code_hash: await codeHash(code), expires_at, created_by: by, created_at: new Date().toISOString() });
  if (error) throw new Error("Couldn't make a setup code. Try again.");
  return { code, expires_at };
}
async function useCode(subject: string, code: unknown) {
  if (typeof code !== "string" || !/^\d{6}$/.test(code.replace(/\s/g, ""))) return false;
  const { data } = await admin.from("login_codes").select("*").eq("kind", "member").eq("subject", subject).maybeSingle();
  if (!data || new Date(data.expires_at) < new Date()) return false;
  if (data.code_hash !== await codeHash(code.replace(/\s/g, ""))) return false;
  await admin.from("login_codes").delete().eq("kind", "member").eq("subject", subject);
  return true;
}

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
async function callerName(req: Request) {
  const jwt = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
  const { data } = await admin.auth.getUser(jwt);
  const uid = data?.user?.id; if (!uid) return "";
  const { data: e } = await admin.from("employees").select("name").eq("auth_user_id", uid).maybeSingle();
  if (e) return e.name;
  const { data: m } = await admin.from("report_members").select("name").eq("auth_user_id", uid).maybeSingle();
  return m?.name || "";
}
async function failed(m: any, what: string) {
  const tries = (m.failed_attempts || 0) + 1;
  if (tries >= MAX_TRIES) {
    await admin.from("report_members").update({ failed_attempts: 0, locked_until: new Date(Date.now() + LOCK_MIN * 60000).toISOString() }).eq("id", m.id);
    return json({ error: `${what} Locked for ${LOCK_MIN} minutes.` }, 423);
  }
  await admin.from("report_members").update({ failed_attempts: tries }).eq("id", m.id);
  return json({ error: `${what} ${MAX_TRIES - tries} ${MAX_TRIES - tries === 1 ? "try" : "tries"} left.` }, 401);
}
async function login(m: any, pin: string, code: unknown) {
  if (m.locked_until && new Date(m.locked_until) > new Date()) {
    const mins = Math.ceil((new Date(m.locked_until).getTime() - Date.now()) / 60000);
    return json({ error: `Too many wrong tries. Try again in ${mins} min, or ask your admin to reset your PIN.` }, 423);
  }
  let first = false;
  if (!m.auth_user_id) {
    if (code === undefined || code === null || code === "") {
      return json({ need_code: true, error: "First time signing in? Enter the 6-digit setup code from your admin, then choose your PIN." }, 409);
    }
    if (!await useCode(m.id, code)) return await failed(m, "That setup code is wrong or has expired.");
    await claim(m, pin); first = true;
  }
  const { data, error } = await signIn(m.id, pin);
  if (error || !data.session) return await failed(m, "Wrong PIN.");
  if (m.failed_attempts || m.locked_until) await admin.from("report_members").update({ failed_attempts: 0, locked_until: null }).eq("id", m.id);
  return json({ session: sessionOut(data.session), first });
}
async function isAdminOf(req: Request, ws: string) {
  const me = asCaller(req);
  const [{ data: isWsAdmin }, { data: isPlat }] = await Promise.all([me.rpc("ws_is_admin", { p_ws: ws }), me.rpc("is_platform_admin")]);
  return !!(isWsAdmin || isPlat);
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return json({ error: "Method not allowed" }, 405);
  try {
    const body = await req.json().catch(() => ({}));
    const action = body.action;

    if (action === "login_name") {
      if (!validPin(body.pin)) return json({ error: "PIN must be 4 to 6 digits" }, 400);
      const n = norm(body.name);
      if (!n || n.length > 60) return json({ error: "Type your name" }, 400);
      const { data } = await admin.from("report_members").select("*").eq("workspace_id", String(body.workspace_id || "")).eq("active", true);
      const all = data || [];
      let hit = all.filter((m: any) => norm(m.name) === n);
      if (!hit.length) hit = all.filter((m: any) => norm(m.name).split(" ")[0] === n);
      if (hit.length > 1) return json({ error: "More than one person has that name. Type your full name." }, 409);
      if (!hit.length) return json({ error: "We couldn't find that name. Type it the way your admin added it." }, 404);
      return await login(hit[0], body.pin, body.code);
    }

    if (action === "login") {
      if (!validPin(body.pin)) return json({ error: "PIN must be 4 to 6 digits" }, 400);
      const { data: m } = await admin.from("report_members").select("*").eq("id", String(body.member_id || "")).eq("active", true).maybeSingle();
      if (!m) return json({ error: "That name isn't on the team list" }, 404);
      return await login(m, body.pin, body.code);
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

    if (action === "make_code" || action === "reset_pin") {
      const { data: target } = await admin.from("report_members").select("*").eq("id", String(body.member_id || "")).maybeSingle();
      if (!target) return json({ error: "Person not found" }, 404);
      if (!await isAdminOf(req, target.workspace_id)) return json({ error: "Only an admin can do that" }, 403);
      const by = await callerName(req);
      if (action === "make_code") {
        if (target.auth_user_id) return json({ error: `${target.name} already has a PIN. Use Reset PIN instead.` }, 409);
        return json({ ok: true, ...(await makeCode(target.id, by)) });
      }
      if (target.auth_user_id) await admin.auth.admin.deleteUser(target.auth_user_id);
      await admin.from("report_members").update({ auth_user_id: null, failed_attempts: 0, locked_until: null }).eq("id", target.id);
      return json({ ok: true, ...(await makeCode(target.id, by)) });
    }

    return json({ error: "Unknown action" }, 400);
  } catch (e) {
    return json({ error: (e as Error).message || "Something went wrong" }, 500);
  }
});
