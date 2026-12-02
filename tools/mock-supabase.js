// Fake in-memory Supabase for testing the reports UI offline.
// Demo people: Kapil (admin), Riya (member) and Prusty (member, no PIN yet). Any 4-digit PIN works except 0000.
(function () {
  const ADMIN = "11111111-1111-4111-8111-111111111111", RIYA = "22222222-2222-4222-8222-222222222222";
  const PRU = "33333333-3333-4333-8333-333333333333";
  const people = [{ id: ADMIN, name: "Kapil", role: "admin" }, { id: RIYA, name: "Riya Shah", role: "member" }, { id: PRU, name: "Prusty", role: "member", claimed: false }];
  const T = { report_clients: [], report_sheets: [], report_summaries: [], report_settings: [{ id: 1, agency_name: "Growfast", logo: null, due_day: 5, team: { titles: { "33333333-3333-4333-8333-333333333333": "Google & Meta Ads" }, defaults: { gads: "33333333-3333-4333-8333-333333333333", meta: "33333333-3333-4333-8333-333333333333", manager: "22222222-2222-4222-8222-222222222222" } } }] };
  const KEYS = { report_clients: ["id"], report_sheets: ["client_id", "month", "service"], report_summaries: ["client_id", "month"], report_settings: ["id"] };
  let session = null, uid = null;
  // keep fake data across reloads in this tab, so reload behaviour can be tested
  try { const v = JSON.parse(sessionStorage.getItem("mockdb") || "null"); if (v) { Object.assign(T, v.T); session = v.session; uid = v.uid; } } catch (e) {}
  const persist = () => { try { sessionStorage.setItem("mockdb", JSON.stringify({ T, session, uid })); } catch (e) {} };
  const ok = d => Promise.resolve({ data: d, error: null });
  const uuid = () => "xxxxxxxx-xxxx-4xxx-8xxx-xxxxxxxxxxxx".replace(/x/g, () => (Math.random() * 16 | 0).toString(16));
  function q(table) {
    let op = "select", payload = null, filters = [], single = 0, wantRows = false;
    const api = {
      select() { if (op !== "select") wantRows = true; return api; },
      insert(p) { op = "insert"; payload = p; return api; },
      update(p) { op = "update"; payload = p; return api; },
      upsert(p) { op = "upsert"; payload = p; return api; },
      eq(k, v) { filters.push([k, v]); return api; },
      maybeSingle() { single = 1; return api; }, single() { single = 2; return api; },
      then(res, rej) { return run().then(res, rej); }
    };
    function match(r) { return filters.every(([k, v]) => r[k] === v); }
    function run() {
      const rows = T[table], now = new Date().toISOString();
      let out = [];
      if (op === "select") out = rows.filter(match);
      if (op === "insert") { const r = { id: uuid(), archived: false, ...payload, created_at: now, updated_at: now }; rows.push(r); out = [r]; }
      if (op === "update") rows.filter(match).forEach(r => { Object.assign(r, payload, { updated_at: now }); out.push(r); });
      if (op === "upsert") {
        const k = KEYS[table], ex = rows.find(r => k.every(x => r[x] === payload[x]));
        const r = Object.assign(ex || {}, payload, { updated_at: now, updated_by: uid }); if (!ex) rows.push(r); out = [r];
      }
      if (op !== "select") persist();
      const data = JSON.parse(JSON.stringify(out));
      return ok(single ? (data[0] || null) : data);
    }
    return api;
  }
  window.__mockSupabase = {
    createClient() {
      return {
        auth: {
          getSession: () => ok({ session }), setSession: s => { session = s; persist(); return ok({ session }); },
          signOut: () => { session = null; uid = null; persist(); return ok(null); }, onAuthStateChange: () => ({ data: { subscription: { unsubscribe() {} } } })
        },
        rpc(name) {
          if (name === "login_directory") return ok(people.map(p => ({ id: p.id, name: p.name, claimed: p.claimed !== false })));
          if (name === "my_employee_id") return ok(uid);
          if (name === "is_admin") return ok(uid === ADMIN);
          if (name === "report_team") return ok(people);
          return ok(null);
        },
        from: q,
        functions: {
          invoke(fn, { body }) {
            if (body.pin === "0000") return Promise.resolve({ data: null, error: { context: { json: async () => ({ error: "Wrong PIN. 4 tries left." }) } } });
            uid = body.employee_id; session = { access_token: "t", refresh_token: "r" }; persist(); return ok({ session });
          }
        },
        channel() { const c = { on() { return c; }, subscribe() { return c; } }; return c; }, removeChannel() {}
      };
    }
  };
})();
