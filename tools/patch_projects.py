p='web/index.html';s=open(p).read()
L=s.split('\n')
def rep(a,b):
    global s
    assert s.count(a)==1,(a[:70],s.count(a));s=s.replace(a,b)
# 1 state
rep("let CLD=[],clients=[]","let CLD=[],PROJ=[],clients=[]")
# 2 form: replace sales select line with project picker
i=[n for n,l in enumerate(s.split('\n')) if 'id="c_sales"' in l][0]
lines=s.split('\n');lines[i]="  ${projField(c)}";s='\n'.join(lines)
rep("function clientForm(c){if(WS.isPlatform&&!CLD.length&&!clientForm.f){clientForm.f=1;sb.rpc('client_directory').then(d=>{if(!d.error&&(d.data||[]).length){CLD=d.data;render()}})}",
"""const PROJ_URL='https://projects.growfast.agency';
const projOf=c=>c&&c.project_id?PROJ.find(p=>p.id===c.project_id):null;
const projStatus=p=>p?`<span class="chip pstat" data-st="${esc((p.status||'').toLowerCase().replace(/\\s+/g,'-'))}">${esc(p.status||'—')}</span>`:'';
function projField(c){const cur=projOf(c);
 if(c.id&&c.project_id)return `<div class="f wide"><label>Project in Growfast Projects</label><div class="projcard"><b>${esc(cur?cur.name:'Linked project')}</b>${cur?` <span class="muted">· ${esc(cur.client||'')}</span> ${projStatus(cur)}`:''}${cur&&cur.scope?`<p class="muted">${esc(cur.scope)}</p>`:''}</div><input type="hidden" id="c_proj" value="${esc(c.project_id)}"></div>`;
 const free=PROJ.filter(p=>!p.report_client_id||p.report_client_id===c.id);
 if(!free.length)return `<div class="f wide"><label>Project in Growfast Projects</label><div class="projcard">${PROJ.length?'Every project already has a client here.':'No projects found for this workspace yet.'} Add the project in Growfast Projects first, then come back.</div><input type="hidden" id="c_proj" value=""></div>`;
 return `<div class="f wide"><label for="c_proj">Project in Growfast Projects <span class="req">*</span></label><select id="c_proj"><option value="">${c.id?'Link this client to a project…':'Pick a project…'}</option>${free.map(p=>`<option value="${esc(p.id)}"${p.id===c.project_id?' selected':''}>${esc(p.name)}${WS.isPlatform&&p.client?' · '+esc(p.client):''}${p.status?' · '+esc(p.status):''}</option>`).join('')}</select><p class="muted" style="margin:4px 0 0;font-size:12px">Clients come from Growfast Projects, so both tools stay in step.</p><div id="c_proj_info"></div></div>`}
function clientForm(c){""")
# 3 save: replace sales logic
i=s.index("  if(WS.isPlatform&&$('#c_sales')){");j=s.index('\n',i)
s=s[:i]+"  const pj=($('#c_proj')||{}).value||'';if(!id&&!pj){toast('Pick the client’s project first');$('#c_proj')&&$('#c_proj').focus();return}if(pj)data.project_id=pj;"+s[j:]
# 4 loader
rep("if(WS.isPlatform){const d=await sb.rpc('client_directory');if(!d.error)CLD=d.data||[]}","{const d=await sb.rpc('report_projects',{p_ws:WS.id});if(!d.error)PROJ=d.data||[]}")
rep("clients=r.map(x=>({id:x.id,sales_client_id:x.sales_client_id||'',","clients=r.map(x=>({id:x.id,sales_client_id:x.sales_client_id||'',project_id:x.project_id||'',")
# 5 change listener
i=s.index("document.addEventListener('change',e=>{if(e.target.id!=='c_sales')return;");j=s.index('\n',i)
s=s[:i]+"""document.addEventListener('change',e=>{if(e.target.id!=='c_proj')return;const x=PROJ.find(p=>p.id===e.target.value),nm=document.getElementById('c_name'),inf=document.getElementById('c_proj_info');if(inf)inf.innerHTML=x&&x.scope?`<p class="muted" style="margin:6px 0 0">Scope: ${esc(x.scope)}</p>`:'';if(!x||!nm)return;if(!nm.value.trim()||nm.dataset.auto){nm.value=x.name;nm.dataset.auto='1'}});"""+s[j:]
# 6 new client: refresh projects first
rep("else if(a==='newClient'){touched.clear();","else if(a==='newClient'){{const d=await sb.rpc('report_projects',{p_ws:WS.id});if(!d.error)PROJ=d.data||[]}touched.clear();")
# 7 list: project line under client name
rep("""<div><b>${esc(c.name)}</b><div class="muted">${esc(c.platform||'')}""","""<div><b>${esc(c.name)}</b>${(()=>{const p=projOf(c);return p?`<div class="muted" style="font-size:12px">Project: ${esc(p.name)} ${projStatus(p)}</div>`:(c.project_id?'':`<div style="font-size:12px;color:var(--amber)">Not linked to a project yet</div>`)})()}<div class="muted">${esc(c.platform||'')}""")
# 8 header hint
rep("""<p class="muted" style="margin:4px 0 0">${L.length} active clients</p>""","""<p class="muted" style="margin:4px 0 0">${L.length} active clients · from Growfast Projects${WS.isPlatform?` · <a href="${PROJ_URL}" target="_blank" rel="noopener">Open Projects ↗</a>`:''}</p>""")
# 9 css
rep(".chip.draft{background:var(--amber);color:#3a2200}",".chip.draft{background:var(--amber);color:#3a2200}\n.projcard{padding:12px 14px;border-radius:14px;background:var(--soft);font-size:14px}.projcard p{margin:6px 0 0;white-space:pre-line}\n.chip.pstat{font-size:11px;padding:2px 8px;background:var(--soft);color:var(--mute)}.chip.pstat[data-st=in-progress]{background:color-mix(in srgb,var(--work) 18%,transparent);color:var(--ink)}.chip.pstat[data-st=completed]{background:color-mix(in srgb,var(--done) 22%,transparent);color:var(--ink)}")
open(p,'w').write(s);print('ok')
