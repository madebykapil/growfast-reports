// report-domain: lets a workspace admin connect their own domain (e.g. reports.wmi.nl).
// Actions: add, check, remove. Uses the Vercel API when VERCEL_TOKEN is set as a function secret;
// otherwise it saves the domain as a pending request for the platform admin to connect.
// Secrets: VERCEL_TOKEN (optional), VERCEL_PROJECT_ID, VERCEL_TEAM_ID.
import { createClient } from "npm:@supabase/supabase-js@2";

const URL = Deno.env.get("SUPABASE_URL")!;
const SRK = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const ANON = Deno.env.get("SUPABASE_ANON_KEY")!;
const VT = Deno.env.get("VERCEL_TOKEN") || "";
const VP = Deno.env.get("VERCEL_PROJECT_ID") || "prj_QhDoUmndY1pZIJFreoT9SlMdBnLn";
const VTEAM = Deno.env.get("VERCEL_TEAM_ID") || "team_AbKFfXT2I8UtFJ0tQH3qJ4CZ";
const admin = createClient(URL, SRK, { auth: { persistSession: false, autoRefreshToken: false } });
const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const json = (b: unknown, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { ...cors, "Content-Type": "application/json" } });
const HOST = /^(?=.{4,253}$)([a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$/;
const RESERVED = /(^|\.)(growfast\.agency|vercel\.app|supabase\.co)$/;

async function vercel(path: string, init: RequestInit = {}) {
  const sep = path.includes("?") ? "&" : "?";
  const r = await fetch(`https://api.vercel.com${path}${sep}teamId=${VTEAM}`, { ...init, headers: { Authorization: `Bearer ${VT}`, "Content-Type": "application/json", ...(init.headers || {}) } });
  const j = await r.json().catch(() => ({}));
  return { ok: r.ok, status: r.status, j };
}
function manualRecords(host: string) {
  const parts = host.split(".");
  const apex = parts.length === 2;
  return apex ? [{ type: "A", name: "@", value: "76.76.21.21" }] : [{ type: "CNAME", name: parts.slice(0, -2).join("."), value: "cname.vercel-dns.com" }];
}
async function status(host: string) {
  if (!VT) return { live: false, records: manualRecords(host) };
  const [cfg, pd] = await Promise.all([vercel(`/v6/domains/${host}/config`), vercel(`/v9/projects/${VP}/domains/${host}`)]);
  const records: any[] = [];
  const parts = host.split("."), apex = parts.length === 2;
  if (apex) records.push({ type: "A", name: "@", value: (cfg.j.recommendedIPv4?.[0]?.value?.[0]) || "76.76.21.21" });
  else records.push({ type: "CNAME", name: parts.slice(0, -2).join("."), value: (cfg.j.recommendedCNAME?.[0]?.value || "cname.vercel-dns.com").replace(/\.$/, "") });
  for (const v of (pd.j.verification || [])) records.push({ type: v.type, name: v.domain, value: v.value, reason: "Proves you own the domain" });
  return { live: cfg.ok && cfg.j.misconfigured === false && pd.j.verified !== false, records };
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return json({ error: "Method not allowed" }, 405);
  try {
    const body = await req.json().catch(() => ({}));
    const ws = String(body.workspace_id || "");
    const host = String(body.host || "").trim().toLowerCase().replace(/^https?:\/\//, "").replace(/\/.*$/, "");
    const me = createClient(URL, ANON, { global: { headers: { Authorization: req.headers.get("Authorization") || "" } }, auth: { persistSession: false } });
    const [{ data: isAdmin }, { data: isPlat }] = await Promise.all([me.rpc("ws_is_admin", { p_ws: ws }), me.rpc("is_platform_admin")]);
    if (!isAdmin && !isPlat) return json({ error: "Only a workspace admin can manage domains" }, 403);
    const { data: w } = await admin.from("report_workspaces").select("id,domains,domain_pending,is_platform").eq("id", ws).single();
    if (!w) return json({ error: "Workspace not found" }, 404);
    if (!HOST.test(host)) return json({ error: "Enter a domain like reports.yourcompany.com" }, 400);

    if (body.action === "add") {
      if (RESERVED.test(host) && !isPlat) return json({ error: "That domain can't be used" }, 400);
      const { data: taken } = await admin.from("report_workspaces").select("id").contains("domains", [host]).neq("id", ws).maybeSingle();
      if (taken) return json({ error: "That domain is already used by another workspace" }, 409);
      if (!VT) {
        await admin.from("report_workspaces").update({ domain_pending: host }).eq("id", ws);
        return json({ host, mode: "pending", live: false, records: manualRecords(host), note: "Add the DNS record below. The platform team will finish connecting the domain." });
      }
      const add = await vercel(`/v10/projects/${VP}/domains`, { method: "POST", body: JSON.stringify({ name: host }) });
      if (!add.ok && add.j?.error?.code !== "domain_already_in_use_by_project" && add.status !== 409) {
        return json({ error: add.j?.error?.message || "Couldn't add the domain" }, 400);
      }
      const domains = Array.from(new Set([...(w.domains || []), host]));
      await admin.from("report_workspaces").update({ domains, domain_pending: null }).eq("id", ws);
      return json({ host, mode: "auto", ...(await status(host)) });
    }
    if (body.action === "check") {
      if (!(w.domains || []).includes(host) && w.domain_pending !== host) return json({ error: "That domain isn't on this workspace" }, 404);
      return json({ host, mode: VT ? "auto" : "pending", ...(await status(host)) });
    }
    if (body.action === "remove") {
      if (w.is_platform && host === "reports.growfast.agency") return json({ error: "The main domain can't be removed" }, 400);
      if (VT && (w.domains || []).includes(host)) await vercel(`/v9/projects/${VP}/domains/${host}`, { method: "DELETE" });
      const domains = (w.domains || []).filter((d: string) => d !== host);
      await admin.from("report_workspaces").update({ domains, domain_pending: w.domain_pending === host ? null : w.domain_pending }).eq("id", ws);
      return json({ ok: true });
    }
    return json({ error: "Unknown action" }, 400);
  } catch (e) {
    return json({ error: (e as Error).message || "Something went wrong" }, 500);
  }
});
