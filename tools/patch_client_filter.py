p='web/index.html';s=open(p).read()
def rep(a,b):
    global s
    assert s.count(a)==1,(a[:70],s.count(a));s=s.replace(a,b)
rep('<div class="pick" style="min-width:220px"><label for="cl">Project</label><select id="cl"><option value="">No projects yet</option></select></div>',
 '<div class="picks"><div class="pick" id="clfWrap" hidden><label for="clf">Client</label><select id="clf"><option value="">All clients</option></select></div><div class="pick" style="min-width:200px"><label for="cl">Project</label><select id="cl"><option value="">No projects yet</option></select></div></div>')
rep(".pick{display:flex;flex-direction:column;gap:6px}",".pick{display:flex;flex-direction:column;gap:6px}.picks{display:flex;gap:12px;flex-wrap:wrap;align-items:end}.pick[hidden]{display:none}#clf{min-width:170px}")
# state + persistence
rep("const remember=()=>{try{localStorage.setItem('crh',JSON.stringify({cid:S.cid,","const remember=()=>{try{localStorage.setItem('crh',JSON.stringify({client:S.client,cid:S.cid,")
rep("if(v.cid)S.cid=v.cid;","if(v.cid)S.cid=v.cid;if(typeof v.client==='string')S.client=v.client;")
rep("const S={view:'',cid:'',","const S={view:'',client:'',cid:'',")
# live filtered by client
rep("const live=()=>clients.filter(c=>!c.archived).sort(","const clientOf=c=>{const p=c&&c.project_id&&typeof PROJ!=='undefined'?PROJ.find(x=>x.id===c.project_id):null;return p&&p.client?p.client:'No client'};\nconst allLive=()=>clients.filter(c=>!c.archived);\nconst live=()=>allLive().filter(c=>!S.client||clientOf(c)===S.client).sort(")
# render pickers
rep(" const L=live();if(!L.find(c=>c.id===S.cid))S.cid=L[0]?L[0].id:'';",
""" {const names=[...new Set([...allLive().map(clientOf),...PROJ.map(p=>p.client||'No client')])].sort((a,b)=>a.localeCompare(b));
  if(S.client&&!names.includes(S.client))S.client='';
  $('#clfWrap').hidden=names.length<2;
  $('#clf').innerHTML=`<option value="">All clients</option>`+names.map(n=>{const k=allLive().filter(c=>clientOf(c)===n).length;return `<option value="${esc(n)}"${n===S.client?' selected':''}>${esc(n)} (${k})</option>`}).join('')}
 const L=live();if(!L.find(c=>c.id===S.cid))S.cid=L[0]?L[0].id:'';""")
rep("'<option value=\"\">No projects yet</option>';\n const y=","(S.client?`<option value=\"\">No projects for ${esc(S.client)} yet</option>`:'<option value=\"\">No projects yet</option>');\n const y=")
# change handler
rep(" if(t.id==='cl'){if(!leave()){t.value=S.cid;return}S.cid=t.value;remember();render()}",
 " if(t.id==='cl'){if(!leave()){t.value=S.cid;return}S.cid=t.value;remember();render()}\n if(t.id==='clf'){if(!leave()){t.value=S.client;return}S.client=t.value;S.cid='';S.edit=null;remember();render()}")
# add-project picker: respect client filter
rep("const free=PROJ.filter(p=>!p.report_client_id||p.report_client_id===c.id);","const free=PROJ.filter(p=>(!p.report_client_id||p.report_client_id===c.id)&&(!S.client||c.id||(p.client||'No client')===S.client));")
# list heading mentions filter
rep("${L.length} active project${L.length===1?'':'s'} · from Growfast Projects","${L.length} active project${L.length===1?'':'s'}${S.client?' for '+esc(S.client):''} · from Growfast Projects")
open(p,'w').write(s);print('ok')
