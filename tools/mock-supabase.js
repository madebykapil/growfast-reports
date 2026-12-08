// Fake in-memory Supabase for testing the reports UI offline.
// Workspaces: "growfast" (GrowFast Teams people: Kapil admin, Riya Shah, Prusty with no PIN yet)
// and "wmi" (own people: Jordy admin, Sanne member with no PIN yet). Any 4-digit PIN works except 0000.
// Open with ?ws=wmi to test the WMI workspace. Data is kept in sessionStorage so reloads can be tested.
(function () {
  const ADMIN = "11111111-1111-4111-8111-111111111111", RIYA = "22222222-2222-4222-8222-222222222222", PRU = "33333333-3333-4333-8333-333333333333";
  const GF = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa", WMI = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb";
  const JORDY = "44444444-4444-4444-8444-444444444444", SANNE = "55555555-5555-4555-8555-555555555555";
  const employees = [{ id: ADMIN, name: "Kapil", role: "admin", claimed: true }, { id: RIYA, name: "Riya Shah", role: "member", claimed: true }, { id: PRU, name: "Prusty", role: "member", claimed: false }];
  const T = {
    report_workspaces: [
      { id: GF, slug: "growfast", name: "Growfast", logo: null, brand: { primary: "#5B4BFF", accent: "#FF9F1C" }, domains: ["reports.growfast.agency"], domain_pending: null, due_day: 5, teams_linked: true, is_platform: true,
        team: { titles: { [PRU]: "Google & Meta Ads" }, defaults: { gads: PRU, meta: PRU, manager: RIYA } } },
      { id: WMI, slug: "wmi", name: "We make it", logo: "data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxMjAgMTIwIj48cmVjdCB3aWR0aD0iMTIwIiBoZWlnaHQ9IjEyMCIgcng9IjMwIiBmaWxsPSIjMEQwRDBFIi8+PGcgdHJhbnNmb3JtPSJ0cmFuc2xhdGUoMTkuNSAyOC40KSBzY2FsZSgxLjUpIiBmaWxsPSIjRERGRjAwIj48cGF0aCBkPSJNMzMuODMzNCAzNy4wOTg2TDI3Ljc4MjMgMjYuNDY2N0MyNy4zNzkgMjUuNzU3IDI3LjM3OTYgMjQuODg3OSAyNy43ODU2IDI0LjE4MDFMMzguNzkwMiA1LjA2NDg3QzM5LjIwMTQgNC4zNDY3MSAzOS45NjUxIDMuOTA0MzYgNDAuNzkxOSAzLjkwNDM2SDUyLjUxOEM1My43MTM2IDMuOTA0MzYgNTQuNDYyMyA1LjE5NjkyIDUzLjg2ODQgNi4yMzQ0OUwzNi4xMzI5IDM3LjEwMTJDMzUuNjIyOSAzNy45OTA1IDM0LjM0MDEgMzcuOTg4NSAzMy44MzM0IDM3LjA5ODZaIi8+PHBhdGggZD0iTTAuMjAxNDIyIDYuNDg2MzJMMTcuOTQyMSAzNy4zNTNDMTguMzU5MSAzOC4wNzc3IDE5LjI4NDEgMzguMzI3NSAyMC4wMDg4IDM3LjkxMThDMjAuNzMzNSAzNy40OTQ4IDIwLjk4MzMgMzYuNTY5OCAyMC41NjcgMzUuODQ1MkwyLjgyNTU4IDQuOTc4NDNDMi40MDkyNSA0LjI1MzExIDEuNDg0MjMgNC4wMDM5NyAwLjc1OTU2IDQuNDE5NjVDMC4wMzQ4OTExIDQuODM2NjIgLTAuMjE0OTA1IDUuNzYxNjUgMC4yMDE0MjIgNi40ODYzMloiLz48cGF0aCBkPSJNOC4xMzUzMyA2LjQ4NjMyTDI1Ljg3NiAzNy4zNTNDMjYuMjkzIDM4LjA3NzcgMjcuMjE3NCAzOC4zMjc1IDI3Ljk0MjcgMzcuOTExOEMyOC42NjY3IDM3LjQ5NDggMjguOTE2NSAzNi41Njk4IDI4LjUwMDIgMzUuODQ1MkwxMC43NTk1IDQuOTc4NDNDMTAuMzQzMiA0LjI1MzExIDkuNDE4MTMgNC4wMDM5NyA4LjY5MjgyIDQuNDE5NjVDNy45Njg4IDQuODM2NjIgNy43MTgzNSA1Ljc2MTY1IDguMTM1MzMgNi40ODYzMloiLz48cGF0aCBkPSJNMzAuNDkzNSA0Ljk3ODIyTDE5LjM2NCAyNC4zNDI2QzE4Ljk0NyAyNS4wNjY2IDE5LjE5NjggMjUuOTkyMyAxOS45MjIxIDI2LjQwOEMyMC42NDYxIDI2LjgyNSAyMS41NzE4IDI2LjU3NTIgMjEuOTg4MSAyNS44NTA1TDMzLjExNzcgNi40ODYxMUMzMy41MzQgNS43NjE0NCAzMy4yODQyIDQuODM2NDEgMzIuNTU5NiA0LjQyMDA5QzMxLjgzNDkgNC4wMDM3NiAzMC45MDk5IDQuMjUzNTUgMzAuNDkzNSA0Ljk3ODIyWiIvPjxwYXRoIGQ9Ik0xNi4yODc0IDYuNDg2NDlMMjMuMTU1NSAxOC40MzUxQzIzLjU3MTggMTkuMTU5NyAyNC40OTY4IDE5LjQwOTUgMjUuMjIxNSAxOC45OTM5QzI1Ljk0NjIgMTguNTc2OSAyNi4xOTUzIDE3LjY1MTkgMjUuNzc5IDE2LjkyNzJMMTguOTExNSA0Ljk3ODYxQzE4LjQ5NTIgNC4yNTMyOSAxNy41NzAyIDQuMDA0MTQgMTYuODQ0OSA0LjQxOTgyQzE2LjEyMDkgNC44MzY4IDE1Ljg3MTEgNS43NjE4MiAxNi4yODc0IDYuNDg2NDlaIi8+PC9nPjwvc3ZnPgo=", brand: { primary: "#DDFF00", accent: "#37B79F", look: "dark", surface: "neutral", font: "cabinet" }, domains: [], domain_pending: null, due_day: 5, teams_linked: false, is_platform: false, team: {} }],
    report_members: [{ id: JORDY, workspace_id: WMI, name: "Jordy", role: "admin", active: true, claimed: true }, { id: SANNE, workspace_id: WMI, name: "Sanne", role: "member", active: true, claimed: false }],
    report_clients: [], report_sheets: [], report_summaries: [], report_changes: []
  };
  const KEYS = { report_clients: ["id"], report_sheets: ["client_id", "month", "service"], report_summaries: ["client_id", "month"], report_workspaces: ["id"], report_members: ["id"] };
  let session = null, uid = null;
  try { const v = JSON.parse(sessionStorage.getItem("mockdb") || "null"); if (v) { Object.assign(T, v.T); T.report_changes = T.report_changes || []; session = v.session; uid = v.uid; if (v.emp) v.emp.forEach((e, i) => employees[i] && (employees[i].claimed = e)); } } catch (e) {}
  const persist = () => { try { sessionStorage.setItem("mockdb", JSON.stringify({ T, session, uid, emp: employees.map(e => e.claimed) })); } catch (e) {} };
  const ok = d => Promise.resolve({ data: d, error: null });
  const uuid = () => "xxxxxxxx-xxxx-4xxx-8xxx-xxxxxxxxxxxx".replace(/x/g, () => (Math.random() * 16 | 0).toString(16));
  const wsOf = id => T.report_workspaces.find(w => w.id === id);
  const person = ws => { const w = wsOf(ws); if (!w) return null; if (w.teams_linked) return employees.find(e => e.id === uid) ? uid : null; const m = T.report_members.find(m => m.workspace_id === ws && m.id === uid && m.active); return m ? m.id : null; };
  const role = ws => { const p = person(ws); if (!p) return null; const w = wsOf(ws); return w.teams_linked ? employees.find(e => e.id === p).role : T.report_members.find(m => m.id === p).role; };
  function q(table) {
    let op = "select", payload = null, filters = [], single = 0;
    const api = {
      select() { return api; }, order() { return api; },
      insert(p) { op = "insert"; payload = p; return api; }, delete() { op = "delete"; return api; }, update(p) { op = "update"; payload = p; return api; }, upsert(p) { op = "upsert"; payload = p; return api; },
      eq(k, v) { filters.push([k, v]); return api; }, maybeSingle() { single = 1; return api; }, single() { single = 2; return api; },
      then(res, rej) { return run().then(res, rej); }
    };
    const match = r => filters.every(([k, v]) => r[k] === v);
    function run() {
      const rows = T[table], now = new Date().toISOString(); let out = [];
      if (op === "select") out = rows.filter(match);
      if (op === "insert") { const r = { id: uuid(), archived: false, active: true, ...payload, created_at: now, updated_at: now }; rows.push(r); out = [r]; }
      if (op === "update") rows.filter(match).forEach(r => { Object.assign(r, payload, { updated_at: now }); out.push(r); });
      if (op === "upsert") { const k = KEYS[table], ex = rows.find(r => k.every(x => r[x] === payload[x])); const r = Object.assign(ex || {}, payload, { updated_at: now, updated_by: uid }); if (!ex) rows.push(r); out = [r]; }
      if (op === "delete") { for (let i = rows.length - 1; i >= 0; i--) if (match(rows[i])) { out.push(rows[i]); rows.splice(i, 1); } }
      if (op === "insert" && table === "report_changes") out[0].created_by = uid;
      if (op !== "select") persist();
      const data = JSON.parse(JSON.stringify(out));
      return ok(single ? (data[0] || null) : data);
    }
    return api;
  }
  const fail = msg => Promise.resolve({ data: null, error: { context: { json: async () => ({ error: msg }) } } });
  window.__mockSupabase = {
    createClient() {
      return {
        auth: {
          getSession: () => ok({ session }), setSession: s => { session = s; persist(); return ok({ session }); },
          signOut: () => { session = null; uid = null; persist(); return ok(null); }, onAuthStateChange: () => ({ data: { subscription: { unsubscribe() {} } } })
        },
        rpc(name, a = {}) {
          if (name === "workspace_by_host") { const w = a.p_slug ? T.report_workspaces.find(x => x.slug === a.p_slug) : (T.report_workspaces.find(x => x.domains.includes(a.p_host)) || T.report_workspaces.find(x => x.is_platform)); return ok(w ? [{ id: w.id, slug: w.slug, name: w.name, logo: w.logo, brand: w.brand, teams_linked: w.teams_linked }] : []); }
          if (name === "login_directory") return ok(employees.map(p => ({ id: p.id, name: p.name, claimed: p.claimed })));
          if (name === "report_directory") return ok(T.report_members.filter(m => m.workspace_id === a.p_ws && m.active).map(m => ({ id: m.id, name: m.name, claimed: !!m.claimed })));
          if (name === "ws_person") return ok(person(a.p_ws));
          if (name === "ws_is_admin") return ok(role(a.p_ws) === "admin");
          if (name === "is_platform_admin") return ok(role(GF) === "admin");
          if (name === "report_team") { const w = wsOf(a.p_ws); if (!person(a.p_ws)) return ok([]); return ok(w.teams_linked ? employees.map(e => ({ id: e.id, name: e.name, role: e.role, claimed: e.claimed })) : T.report_members.filter(m => m.workspace_id === a.p_ws && m.active).map(m => ({ id: m.id, name: m.name, role: m.role, claimed: !!m.claimed }))); }
          if (name === "report_projects") { const w = wsOf(a.p_ws); if (!person(a.p_ws)) return ok([]); const P = [{ id: "p-gv", name: "Green Vitality", client: "We Make It", sc: "sc-wmi", status: "In progress", scope: "- Website improvements\n- SEO\n- Google Ads" }, { id: "p-mylene", name: "Mylene", client: "We Make It", sc: "sc-wmi", status: "In progress", scope: "Fast, working site" }, { id: "p-lewis", name: "Lewis", client: "We Make It", sc: "sc-wmi", status: "Not started", scope: "Website re-design" }, { id: "p-gfweb", name: "Website", client: "Growfast Digital Studio", sc: "sc-gf", status: "In progress", scope: "" }]; return ok(P.filter(p => w.is_platform || p.sc === "sc-wmi").map(p => ({ id: p.id, name: p.name, client: p.client, status: p.status, scope: p.scope, owner_name: "", report_client_id: (T.report_clients.find(c => c.workspace_id === a.p_ws && c.project_id === p.id) || {}).id || null }))); }
          if (name === "create_workspace") { if (role(GF) !== "admin") return fail("Only the platform admin can create workspaces"); const id = uuid(); T.report_workspaces.push({ id, slug: a.p_slug, name: a.p_name, logo: null, brand: { primary: "#5B4BFF", accent: "#FF9F1C" }, domains: [], domain_pending: null, due_day: 5, team: {}, teams_linked: false, is_platform: false }); T.report_members.push({ id: uuid(), workspace_id: id, name: a.p_admin, role: "admin", active: true }); persist(); return ok(id); }
          return ok(null);
        },
        from: q,
        functions: {
          invoke(fn, { body }) {
            if (fn === "pin-auth" || fn === "report-pin-auth") {
              if (body.action === "reset_pin") { const m = T.report_members.find(x => x.id === body.member_id); if (m) m.claimed = false; persist(); return ok({ ok: true }); }
              if (body.pin === "0000") return fail("Wrong PIN. 4 tries left.");
              const id = body.employee_id || body.member_id; uid = id; session = { access_token: "t", refresh_token: "r" };
              const e = employees.find(x => x.id === id); if (e) e.claimed = true; const m = T.report_members.find(x => x.id === id); if (m) m.claimed = true;
              persist(); return ok({ session });
            }
            if (fn === "report-domain") {
              const w = wsOf(body.workspace_id);
              if (body.action === "add") { w.domain_pending = body.host; persist(); return ok({ host: body.host, mode: "pending", live: false, records: [{ type: "CNAME", name: body.host.split(".")[0], value: "cname.vercel-dns.com" }] }); }
              if (body.action === "check") return ok({ host: body.host, mode: "pending", live: false, records: [{ type: "CNAME", name: body.host.split(".")[0], value: "cname.vercel-dns.com" }] });
              if (body.action === "remove") { w.domains = w.domains.filter(d => d !== body.host); persist(); return ok({ ok: true }); }
            }
            return fail("Unknown function");
          }
        },
        channel() { const c = { on() { return c; }, subscribe() { return c; } }; return c; }, removeChannel() {}
      };
    }
  };
})();
