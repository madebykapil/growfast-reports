"""One-off patch: multi-agency workspaces with white-label branding and custom domains."""
import sys
P = 'web/index.html'
s = open(P).read()
def rep(a, b, n=1):
    global s
    if a not in s:
        sys.exit('MISSING: ' + a[:110])
    s = s.replace(a, b, n)

# ---------- CSS: text colour on brand colours follows contrast ----------
rep("nav a.on{background:var(--work);color:#fff}", "nav a.on{background:var(--work);color:var(--onwork,#fff)}")
rep(".tick.on{background:var(--work);color:#fff;", ".tick.on{background:var(--work);color:var(--onwork,#fff);")
rep(".btn.pri,.btn.acc{background:var(--work);color:#fff;", ".btn.pri,.btn.acc{background:var(--work);color:var(--onwork,#fff);")
rep(".btn.pri{background:var(--work);color:#fff;", ".btn.pri{background:var(--work);color:var(--onwork,#fff);")
rep(".hero{background:var(--work);color:#fff;", ".hero{background:var(--work);color:var(--onwork,#fff);")
s = s.replace("background:var(--lunch);color:#3a2200", "background:var(--lunch);color:var(--onacc,#3a2200)")
rep(".draftnote{", """.swatches{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.swatches button{width:32px;height:32px;border-radius:10px;border:2px solid var(--panel);box-shadow:0 0 0 1px var(--line);cursor:pointer}
.colorrow{display:flex;gap:14px;flex-wrap:wrap;align-items:flex-end}
.colorrow input[type=color]{width:56px;height:44px;border:0;border-radius:12px;padding:0;background:none;cursor:pointer}
.brandprev{display:flex;align-items:center;gap:10px;padding:12px 14px;border-radius:16px;background:var(--soft);flex-wrap:wrap}
.dnsrec{width:100%;border-collapse:collapse;margin-top:8px;font-size:14px}.dnsrec td,.dnsrec th{padding:8px;border-bottom:1px solid var(--line);text-align:left}.dnsrec code{font-size:13px;word-break:break-all}
.wslink{font-size:13px;word-break:break-all}
.draftnote{""")

# ---------- head + login copy ----------
rep('<div class="brand"><img src="icon.svg" alt="">Growfast Reports</div>', '<div class="brand" id="loginBrand"><img src="icon.svg" alt="" id="loginLogo"><span id="loginName">Reports</span></div>')
rep('<div class="lead">Tap your name. Use the same PIN as GrowFast Teams.</div>', '<div class="lead" id="loginLead">Tap your name.</div>')

# ---------- client + workspace globals ----------
rep('const sb=SBLIB?SBLIB.createClient(SUPABASE_URL,SUPABASE_KEY,{auth:{persistSession:true,autoRefreshToken:true,storageKey:"gf-reports-auth"}}):null;',
'''const sb0=SBLIB?SBLIB.createClient(SUPABASE_URL,SUPABASE_KEY,{auth:{persistSession:false,autoRefreshToken:false}}):null;
let sb=null,WS=null,isPlat=false,workspaces=[],people=[],domainInfo=null;
const WSQ=(()=>{try{return new URLSearchParams(location.search).get('ws')||''}catch(e){return''}})();''')
rep("let db=sb,user=null,dl=true,", "let db=null,user=null,dl=true,")

# ---------- branding helpers ----------
rep("const logoOK=()=>true;const logoSrc=()=>customLogo()?settings.logo:GF_LOGO;", r"""const logoOK=()=>true;
const brandP=()=>((settings.brand||WS&&WS.brand||{}).primary)||'#5B4BFF',brandA=()=>((settings.brand||WS&&WS.brand||{}).accent)||'#FF9F1C';
const initialsLogo=(n,col)=>'data:image/svg+xml;base64,'+btoa(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120"><rect width="120" height="120" rx="30" fill="${col}"/><text x="60" y="76" font-family="Arial,Helvetica,sans-serif" font-size="46" font-weight="700" fill="${onColor(col)}" text-anchor="middle">${String(initials(n||'A')).replace(/[^A-Z0-9]/gi,'').slice(0,2)||'A'}</text></svg>`);
const isGrowfastWs=()=>!!(WS&&WS.slug==='growfast');
const logoSrc=()=>customLogo()?settings.logo:(isGrowfastWs()?GF_LOGO:initialsLogo(settings.name||WS&&WS.name,brandP()));
function hexLum(h){const m=/^#?([0-9a-f]{6})$/i.exec(h||'');if(!m)return .5;const n=parseInt(m[1],16),c=[n>>16&255,n>>8&255,n&255].map(v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)});return .2126*c[0]+.7152*c[1]+.0722*c[2]}
const onColor=h=>hexLum(h)>.42?'#1B1A3A':'#FFFFFF';
const validHex=h=>/^#[0-9a-f]{6}$/i.test(h||'');
function applyBrand(){const r=document.documentElement.style,p=brandP(),a=brandA();if(validHex(p)){r.setProperty('--work',p);r.setProperty('--onwork',onColor(p))}if(validHex(a)){r.setProperty('--lunch',a);r.setProperty('--onacc',onColor(a))}
 const nm=(settings.name||WS&&WS.name||'Reports'),src=logoSrc();document.title=nm+' Reports';
 let fav=document.querySelector('link[rel=icon]');if(fav){fav.href=src;fav.type=src.startsWith('data:image/svg')?'image/svg+xml':'image/png'}
 const ll=$('#loginLogo');if(ll&&ll.getAttribute('src')!==src)ll.src=src;const ln=$('#loginName');if(ln)ln.textContent=nm+' Reports';
 const tc=document.querySelector('meta[name=theme-color]');if(tc&&validHex(p))tc.content=p}""")
rep(" const lg=$('#logo'),src=customLogo()?settings.logo:'icon.svg',im=lg.querySelector('img');if(im&&im.getAttribute('src')!==src)im.src=src;",
    " const lg=$('#logo'),src=logoSrc(),im=lg.querySelector('img');if(im&&im.getAttribute('src')!==src)im.src=src;")

# ---------- loaders ----------
rep(" clients:async()=>{const r=await must(sb.from('report_clients').select('*'));", " clients:async()=>{const r=await must(sb.from('report_clients').select('*').eq('workspace_id',WS.id));")
i = s.index(" settings:async()=>{const r=await must(sb.from('report_settings')")
j = s.index("};", s.index(" team:async()=>{", i)) + 2
s = s[:i] + r""" settings:async()=>{const r=await must(sb.from('report_workspaces').select('*').eq('id',WS.id).single());settings={name:r.name,dueDay:r.due_day,logo:r.logo,team:r.team||{},brand:r.brand||{},domains:r.domains||[],domainPending:r.domain_pending||'',teamsLinked:r.teams_linked,isPlatform:r.is_platform};WS.name=r.name;WS.brand=r.brand;applyBrand()},
 team:async()=>{const r=await must(sb.rpc('report_team',{p_ws:WS.id}));const o={};(r||[]).forEach(x=>o[x.id]={name:x.name,role:x.role,active:true,claimed:x.claimed});members=o},
 people:async()=>{if(WS.teams_linked||!isAdmin){people=[];return}people=await must(sb.from('report_members').select('id,name,role,active,created_at').eq('workspace_id',WS.id).order('name'))},
 workspaces:async()=>{if(!isPlat||!isGrowfastWs()){workspaces=[];return}workspaces=await must(sb.from('report_workspaces').select('id,slug,name,domains,domain_pending,teams_linked,is_platform,created_at').order('created_at'))}};""" + s[j:]
rep("const TBL={report_clients:'clients',report_sheets:'sheets',report_summaries:'summaries',report_settings:'settings'};",
    "const TBL={report_clients:'clients',report_sheets:'sheets',report_summaries:'summaries',report_workspaces:'settings',report_members:'team'};")
rep("async function loadT(k){try{await LOADERS[k]();later()}catch(e){console.warn('load '+k,e)}}",
    "async function loadT(k){try{await LOADERS[k]();if(k==='settings'&&isPlat)await LOADERS.workspaces();if(k==='team')await LOADERS.people();later()}catch(e){console.warn('load '+k,e)}}")

# ---------- enter app ----------
rep(" const[a,b]=await Promise.all([sb.rpc('my_employee_id'),sb.rpc('is_admin')]);me=a.data||null;isAdmin=!!b.data;\n if(!me){await sb.auth.signOut();showLogin('Your account isn’t on the active team list. Ask your admin.');return}",
    " const[a,b,c]=await Promise.all([sb.rpc('ws_person',{p_ws:WS.id}),sb.rpc('ws_is_admin',{p_ws:WS.id}),sb.rpc('is_platform_admin')]);me=a.data||null;isAdmin=!!b.data;isPlat=!!c.data;\n if(!me){await sb.auth.signOut();showLogin(`You aren’t on ${WS.name}’s team list. Ask your admin.`);return}")

# ---------- login ----------
rep(" const d=await sb.rpc('login_directory');directory=d.data||[];renderPeople();",
    " applyBrand();$('#loginLead').textContent=WS.teams_linked?'Tap your name. Use the same PIN as GrowFast Teams.':'Tap your name. First time? You’ll create a 4-digit PIN.';\n const d=WS.teams_linked?await sb.rpc('login_directory'):await sb.rpc('report_directory',{p_ws:WS.id});directory=d.data||[];renderPeople();")
rep("let last=null;try{last=localStorage.getItem('gfrLastEmp')}catch(e){}", "let last=null;try{last=localStorage.getItem('gfrLastEmp:'+WS.slug)}catch(e){}")
rep("try{localStorage.setItem('gfrLastEmp',pickEmp.id)}catch(e){}", "try{localStorage.setItem('gfrLastEmp:'+WS.slug,pickEmp.id)}catch(e){}")
rep("$('#pinBack').onclick=()=>{try{localStorage.removeItem('gfrLastEmp')}catch(e){}", "$('#pinBack').onclick=()=>{try{localStorage.removeItem('gfrLastEmp:'+WS.slug)}catch(e){}")
rep("$('#pinSub').textContent=p.claimed?'Same PIN as GrowFast Teams.':'Create a 4-digit PIN. It works here and in GrowFast Teams.';",
    "$('#pinSub').textContent=p.claimed?(WS.teams_linked?'Same PIN as GrowFast Teams.':'Enter your 4-digit PIN.'):(WS.teams_linked?'Create a 4-digit PIN. It works here and in GrowFast Teams.':'Create a 4-digit PIN you’ll use to sign in.');")
rep(" try{const{data,error}=await sb.functions.invoke('pin-auth',{body:{action:'login',employee_id:pickEmp.id,pin:pinBuf}});",
    " try{const{data,error}=WS.teams_linked?await sb.functions.invoke('pin-auth',{body:{action:'login',employee_id:pickEmp.id,pin:pinBuf}}):await sb.functions.invoke('report-pin-auth',{body:{action:'login',member_id:pickEmp.id,pin:pinBuf}});")

# ---------- boot: find the workspace first ----------
rep(""" if(!sb){$('#login').classList.remove('hidden');$('#noPeople').textContent='Couldn’t load. Check your connection and reload.';return}
 const{data}=await sb.auth.getSession();""", """ if(!sb0){$('#login').classList.remove('hidden');$('#noPeople').textContent='Couldn’t load. Check your connection and reload.';return}
 const wr=await sb0.rpc('workspace_by_host',{p_host:location.hostname,p_slug:WSQ||null});WS=(wr.data||[])[0]||null;
 if(!WS){$('#login').classList.remove('hidden');$('#pickStep').innerHTML='<h2>Workspace not found</h2><p class="lead">Check the address you were given, or ask your agency for the right link.</p>';return}
 settings={name:WS.name,logo:WS.logo,brand:WS.brand||{},team:{}};applyBrand();
 sb=SBLIB.createClient(SUPABASE_URL,SUPABASE_KEY,{auth:{persistSession:true,autoRefreshToken:true,storageKey:'gf-reports-auth:'+WS.slug}});db=sb;
 try{const k='gfr:ws';const prev=localStorage.getItem(k);if(prev!==WS.slug){localStorage.setItem(k,WS.slug)}}catch(e){}
 const{data}=await sb.auth.getSession();""")

# ---------- writes go to the workspace ----------
rep("data.manager=data.manager||null;", "data.manager=data.manager||null;if(!id)data.workspace_id=WS.id;")
rep("try{await must(sb.from('report_settings').update({team:{...(settings.team||{}),defaults:d}}).eq('id',1));", "try{await must(sb.from('report_workspaces').update({team:{...(settings.team||{}),defaults:d}}).eq('id',WS.id));")
rep("try{await must(sb.from('report_settings').update({agency_name:$('#ag').value.trim()||'Growfast',due_day:Math.min(28,Math.max(1,d))}).eq('id',1));",
    "try{await must(sb.from('report_workspaces').update({name:$('#ag').value.trim()||WS.name,due_day:Math.min(28,Math.max(1,d))}).eq('id',WS.id));")
rep("else if(a==='rmLogo'){try{await must(sb.from('report_settings').update({logo:null}).eq('id',1));await loadT('settings');toast('Back to the Growfast logo')}",
    "else if(a==='rmLogo'){try{await must(sb.from('report_workspaces').update({logo:null}).eq('id',WS.id));await loadT('settings');toast('Logo removed')}")
rep("try{await must(sb.from('report_settings').update({team:{...(settings.team||{}),titles:ti}}).eq('id',1));", "try{await must(sb.from('report_workspaces').update({team:{...(settings.team||{}),titles:ti}}).eq('id',WS.id));")
rep("const url=await shrinkLogo(f);await must(sb.from('report_settings').update({logo:url}).eq('id',1));", "const url=await shrinkLogo(f);await must(sb.from('report_workspaces').update({logo:url}).eq('id',WS.id));")

# report export colours follow the brand
rep(':root{--ink:#1B1A3A;--mute:#6E6A92;--line:#E4E0F7;--soft:#ECE9FB;--acc:#5B4BFF;', ':root{--ink:#1B1A3A;--mute:#6E6A92;--line:#E4E0F7;--soft:#ECE9FB;--acc:${brandP()};')

# ---------- team overview: people, branding, domain, workspaces ----------
rep(""" <p class="muted">Your team comes from GrowFast Teams and signs in with the same name and PIN. To add or remove someone, use <a href="https://teams.growfast.agency/#admin" style="color:var(--work);font-weight:600">GrowFast Teams → Admin → People</a>.</p>`;""",
""" ${WS.teams_linked?`<p class="muted">Your team comes from GrowFast Teams and signs in with the same name and PIN. To add or remove someone, use <a href="https://teams.growfast.agency/#admin" style="color:var(--work);font-weight:600">GrowFast Teams → Admin → People</a>.</p>`:peopleAdmin()}`;""")
i = s.index("""  <div class="sub" style="margin-top:20px">Logo</div>""")
j = s.index(" return h}", i)
s = s[:i] + """  </div>${brandPanel()}${domainPanel()}${isPlat&&isGrowfastWs()?workspacesPanel():''}`;
""" + s[j:]
rep("<h3>Settings</h3><div class=\"row\" style=\"justify-content:flex-start;align-items:flex-end;gap:16px\">", "<h3>Settings</h3><div class=\"row\" style=\"justify-content:flex-start;align-items:flex-end;gap:16px\">")

PANELS = r'''/* ---------- workspace admin panels ---------- */
const PRESETS=[['#5B4BFF','#FF9F1C'],['#0F766E','#F59E0B'],['#1D4ED8','#22C55E'],['#111827','#F43F5E'],['#7C3AED','#06B6D4'],['#B91C1C','#FBBF24'],['#065F46','#A3E635'],['#0EA5E9','#F97316']];
function peopleAdmin(){
 const rows=people.filter(p=>p.active).map(p=>{const m=members[p.id]||{};return`<tr><td>${who(p.id)}</td><td><select class="prole" data-id="${esc(p.id)}" aria-label="Access"${p.id===me?' disabled':''}><option value="member"${p.role==='member'?' selected':''}>Team member</option><option value="admin"${p.role==='admin'?' selected':''}>Admin</option></select></td><td>${m.claimed?'<span class="chip ready">PIN set</span>':'<span class="chip">Not signed in yet</span>'}</td><td><div class="acts">${m.claimed&&p.id!==me?`<button class="btn sm" data-a="resetPin" data-id="${esc(p.id)}">Reset PIN</button>`:''}${p.id===me?'':S.confirm==='rm'+p.id?`<button class="btn sm danger" data-a="rmPerson" data-id="${esc(p.id)}">Confirm remove</button>`:`<button class="btn sm danger" data-a="askRmPerson" data-id="${esc(p.id)}">Remove</button>`}</div></td></tr>`}).join('');
 return`<p class="muted">People sign in at this workspace's address with their name and a 4-digit PIN they create the first time.</p>
 <div class="row" style="justify-content:flex-start;align-items:flex-end;gap:10px;margin-top:8px"><div class="f" style="flex:1;max-width:280px"><label for="np_name">Add a person</label><input type="text" id="np_name" placeholder="Name" maxlength="60"></div><div class="f" style="width:170px"><label for="np_role">Access</label><select id="np_role"><option value="member">Team member</option><option value="admin">Admin</option></select></div><button class="btn pri" data-a="addPerson">Add person</button></div>
 ${rows?`<div class="scroll" style="margin-top:12px"><table class="stack"><thead><tr><th>Person</th><th>Access</th><th>Sign-in</th><th></th></tr></thead><tbody>${rows}</tbody></table></div>`:''}`}
function brandPanel(){const p=brandP(),a=brandA();
 return`<div class="panel" style="margin-top:18px"><h3>Branding</h3><p class="muted" style="margin-top:-6px">Your name, logo and colours appear in the app, on the login screen and on every client report. ${WS.teams_linked?'':'Nothing mentions Growfast.'}</p>
 <div class="row" style="justify-content:flex-start;align-items:flex-end;gap:16px;margin-top:8px">
  <div class="logo-set"><div class="logo"><img alt="" src="${logoSrc()}"></div><label class="btn filebtn">${customLogo()?'Replace logo':'Upload logo'}<input type="file" id="logoIn" accept="image/png,image/jpeg,image/webp,image/svg+xml"></label>${customLogo()?'<button class="btn danger" data-a="rmLogo">Remove logo</button>':''}</div></div>
 <div class="colorrow" style="margin-top:16px"><div class="f"><label for="br_p">Main colour</label><input type="color" id="br_p" value="${esc(p)}"></div><div class="f"><label for="br_a">Accent colour</label><input type="color" id="br_a" value="${esc(a)}"></div>
  <div class="f"><label>Quick picks</label><div class="swatches">${PRESETS.map(([x,y])=>`<button type="button" data-a="preset" data-p="${x}" data-c="${y}" title="${x} + ${y}" style="background:linear-gradient(135deg,${x} 55%,${y} 55%)"></button>`).join('')}</div></div></div>
 <div class="brandprev" style="margin-top:14px" id="brandPrev"><span class="btn pri" style="pointer-events:none">Main button</span><span class="btn acc" style="pointer-events:none;background:var(--lunch);color:var(--onacc)">Accent</span><span class="chip draft">In progress</span><span class="muted">Preview</span></div>
 <div class="row" style="justify-content:flex-start;margin-top:12px"><button class="btn pri" data-a="saveBrand">Save colours</button><button class="btn" data-a="resetBrand">Reset to default</button></div></div>`}
function domainPanel(){const ds=settings.domains||[],pend=settings.domainPending;
 const base=WS.teams_linked?'reports.growfast.agency':`reports.growfast.agency/?ws=${WS.slug}`;
 const info=domainInfo&&domainInfo.records?`<div class="note" style="margin-top:12px"><b>${domainInfo.live?'✓ '+esc(domainInfo.host)+' is live.':'Add this DNS record where '+esc(domainInfo.host.split('.').slice(-2).join('.'))+' is managed (GoDaddy, Hostinger, Cloudflare…):'}</b>
  ${domainInfo.live?'':`<table class="dnsrec"><thead><tr><th>Type</th><th>Name / host</th><th>Value / points to</th></tr></thead><tbody>${domainInfo.records.map(r=>`<tr><td>${esc(r.type)}</td><td><code>${esc(r.name)}</code></td><td><code>${esc(r.value)}</code>${r.reason?`<div class="muted">${esc(r.reason)}</div>`:''}</td></tr>`).join('')}</tbody></table><p class="muted" style="margin:8px 0 0">${domainInfo.mode==='pending'?'Your domain request is saved. Once the record is added, the platform team connects it and HTTPS is set up automatically.':'DNS changes usually take 5–30 minutes. Then press Check.'}</p>`}</div>`:'';
 return`<div class="panel" style="margin-top:18px"><h3>Your domain</h3><p class="muted" style="margin-top:-6px">Use your own address, like <b>reports.yourcompany.com</b>. Your team signs in there and sees only your branding.</p>
 <div class="muted" style="font-size:14px">Always available at: <a class="wslink" href="https://${esc(base)}" style="color:var(--work)">https://${esc(base)}</a></div>
 ${ds.length?`<table class="dnsrec" style="margin-top:10px"><tbody>${ds.map(d=>`<tr><td><b>${esc(d)}</b></td><td style="text-align:right"><div class="acts"><a class="btn sm" href="https://${esc(d)}" target="_blank" rel="noopener">Open</a><button class="btn sm" data-a="domCheck" data-host="${esc(d)}">Check</button>${WS.teams_linked&&d==='reports.growfast.agency'?'':`<button class="btn sm danger" data-a="domRemove" data-host="${esc(d)}">Remove</button>`}</div></td></tr>`).join('')}</tbody></table>`:''}
 ${pend?`<p class="note" style="margin-top:10px">Waiting to be connected: <b>${esc(pend)}</b> <button class="btn sm" data-a="domCheck" data-host="${esc(pend)}">Show DNS record</button></p>`:''}
 <div class="row" style="justify-content:flex-start;align-items:flex-end;gap:10px;margin-top:12px"><div class="f" style="flex:1;max-width:360px"><label for="dom_in">Connect a domain</label><input type="text" id="dom_in" placeholder="reports.yourcompany.com" autocomplete="off"></div><button class="btn pri" data-a="domAdd">Connect domain</button></div>${info}</div>`}
function workspacesPanel(){const rows=workspaces.filter(w=>!w.is_platform).map(w=>{const link=`https://reports.growfast.agency/?ws=${w.slug}`;return`<tr><td><b>${esc(w.name)}</b><div class="muted">${esc(w.slug)}</div></td><td>${(w.domains||[]).map(d=>`<div>${esc(d)}</div>`).join('')||'<span class="muted">None yet</span>'}${w.domain_pending?`<div class="chip draft" style="margin-top:4px">Requested: ${esc(w.domain_pending)}</div>`:''}</td><td><a class="wslink" href="${esc(link)}" target="_blank" rel="noopener" style="color:var(--work)">${esc(link.replace('https://',''))}</a></td><td><div class="acts"><button class="btn sm" data-a="copyLink" data-link="${esc(link)}">Copy link</button>${w.domain_pending?`<button class="btn sm pri" data-a="approveDom" data-id="${esc(w.id)}">Mark domain connected</button>`:''}</div></td></tr>`}).join('');
 return`<div class="panel" style="margin-top:18px"><h3>Agency workspaces</h3><p class="muted" style="margin-top:-6px">Only you see this. Each agency gets its own clients, team, branding and domain, completely separate from Growfast.</p>
 ${rows?`<div class="scroll"><table class="stack"><thead><tr><th>Agency</th><th>Domains</th><th>Sign-in link</th><th></th></tr></thead><tbody>${rows}</tbody></table></div>`:'<p class="muted">No agency workspaces yet.</p>'}
 <div class="sub" style="margin-top:16px">Create a workspace</div>
 <div class="row" style="justify-content:flex-start;align-items:flex-end;gap:10px"><div class="f" style="width:220px"><label for="nw_name">Agency name</label><input type="text" id="nw_name" placeholder="e.g. WMI" maxlength="80"></div><div class="f" style="width:180px"><label for="nw_slug">Short name (in the link)</label><input type="text" id="nw_slug" placeholder="wmi" maxlength="40"></div><div class="f" style="width:220px"><label for="nw_admin">Their first admin</label><input type="text" id="nw_admin" placeholder="e.g. Jordy" maxlength="60"></div><button class="btn pri" data-a="createWs">Create workspace</button></div></div>`}
async function callFn(name,body){const{data,error}=await sb.functions.invoke(name,{body});if(error){let m='Something went wrong';try{m=(await error.context.json()).error||m}catch(x){}throw new Error(m)}if(data&&data.error)throw new Error(data.error);return data}

'''
rep('/* ---------- questions ---------- */', PANELS + '/* ---------- questions ---------- */')

# ---------- actions ----------
rep("else if(a==='saveEntry')saveEntry(t);", r"""else if(a==='saveEntry')saveEntry(t);
 else if(a==='addPerson'){const n=$('#np_name').value.trim();if(!n){toast('Add a name');return}try{await must(sb.from('report_members').insert({workspace_id:WS.id,name:n,role:$('#np_role').value}));$('#np_name').value='';await loadT('team');toast(n+' added. They create their PIN the first time they sign in.')}catch(e){toast(errText(e))}}
 else if(a==='askRmPerson'){S.confirm='rm'+id;render()}
 else if(a==='rmPerson'){S.confirm=null;try{await must(sb.from('report_members').update({active:false}).eq('id',id));await loadT('team');toast('Removed. Their past entries stay.')}catch(e){toast(errText(e))}}
 else if(a==='resetPin'){try{await callFn('report-pin-auth',{action:'reset_pin',member_id:id});await loadT('team');toast('PIN reset. They create a new one at next sign-in.')}catch(e){toast(e.message)}}
 else if(a==='preset'){$('#br_p').value=t.dataset.p;$('#br_a').value=t.dataset.c;previewBrand()}
 else if(a==='saveBrand'){const p=$('#br_p').value,c=$('#br_a').value;if(!validHex(p)||!validHex(c))return;try{await must(sb.from('report_workspaces').update({brand:{primary:p,accent:c}}).eq('id',WS.id));await loadT('settings');toast('Colours saved')}catch(e){toast(errText(e))}}
 else if(a==='resetBrand'){try{await must(sb.from('report_workspaces').update({brand:{primary:'#5B4BFF',accent:'#FF9F1C'}}).eq('id',WS.id));await loadT('settings');toast('Colours reset')}catch(e){toast(errText(e))}}
 else if(a==='domAdd'){const h=$('#dom_in').value.trim();if(!h){toast('Enter a domain');return}t.disabled=true;try{domainInfo=await callFn('report-domain',{action:'add',workspace_id:WS.id,host:h});await loadT('settings');toast(domainInfo.mode==='pending'?'Domain request saved':'Domain added. Now add the DNS record.')}catch(e){toast(e.message)}t.disabled=false;render()}
 else if(a==='domCheck'){try{domainInfo=await callFn('report-domain',{action:'check',workspace_id:WS.id,host:t.dataset.host});toast(domainInfo.live?'Domain is live':'Not live yet')}catch(e){toast(e.message)}render()}
 else if(a==='domRemove'){if(S.confirm!=='dom'+t.dataset.host){S.confirm='dom'+t.dataset.host;toast('Press Remove again to disconnect '+t.dataset.host);return}S.confirm=null;try{await callFn('report-domain',{action:'remove',workspace_id:WS.id,host:t.dataset.host});domainInfo=null;await loadT('settings');toast('Domain removed')}catch(e){toast(e.message)}}
 else if(a==='createWs'){const n=$('#nw_name').value.trim(),sl=$('#nw_slug').value.trim().toLowerCase(),ad=$('#nw_admin').value.trim();if(!n||!sl||!ad){toast('Fill in agency name, short name and first admin');return}if(!/^[a-z0-9][a-z0-9-]{1,38}[a-z0-9]$/.test(sl)){toast('Short name: 3–40 letters, numbers or dashes');return}
  try{await must(sb.rpc('create_workspace',{p_name:n,p_slug:sl,p_admin:ad}));await LOADERS.workspaces();render();const link='https://reports.growfast.agency/?ws='+sl;try{await navigator.clipboard.writeText(link)}catch(x){}toast(n+' created. Sign-in link copied: '+link)}catch(e){toast(/duplicate|unique/i.test(e.message||'')?'That short name is taken':errText(e))}}
 else if(a==='copyLink'){try{await navigator.clipboard.writeText(t.dataset.link);toast('Link copied')}catch(e){toast(t.dataset.link)}}
 else if(a==='approveDom'){const w=workspaces.find(x=>x.id===id);if(!w)return;try{await must(sb.from('report_workspaces').update({domains:[...new Set([...(w.domains||[]),w.domain_pending])],domain_pending:null}).eq('id',id));await LOADERS.workspaces();render();toast('Marked connected. Make sure the domain is added to the Vercel project too.')}catch(e){toast(errText(e))}}""")
rep("else if(t.classList.contains('ptitle')){", "else if(t.classList.contains('prole')){try{await must(sb.from('report_members').update({role:t.value}).eq('id',t.dataset.id));await loadT('team');toast('Access updated')}catch(x){toast(errText(x))}}\n else if(t.classList.contains('ptitle')){")
rep("document.addEventListener('input',e=>{const t=e.target;if(!t.closest||!t.closest('#view'))return;", "document.addEventListener('input',e=>{const t=e.target;if(t.id==='br_p'||t.id==='br_a')previewBrand();if(t.id==='nw_name'&&$('#nw_slug')&&!$('#nw_slug').dataset.touched)$('#nw_slug').value=t.value.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'').slice(0,40);if(t.id==='nw_slug')t.dataset.touched=1;if(!t.closest||!t.closest('#view'))return;")
rep("function paintNames(){", "function previewBrand(){const p=$('#br_p'),c=$('#br_a'),pv=$('#brandPrev');if(!p||!pv)return;pv.style.setProperty('--work',p.value);pv.style.setProperty('--onwork',onColor(p.value));pv.style.setProperty('--lunch',c.value);pv.style.setProperty('--onacc',onColor(c.value))}\nfunction paintNames(){")
# settings panel copy
rep('<label for="ag">Agency name on reports</label>', '<label for="ag">Agency name</label>')

open(P, 'w').write(s)
print('patched workspaces')
