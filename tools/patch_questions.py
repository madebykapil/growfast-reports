"""One-off patch: adds the client brief and detailed monthly questions to web/index.html."""
import sys
P = 'web/index.html'
s = open(P).read()
def rep(a, b):
    global s
    if a not in s:
        sys.exit('MISSING: ' + a[:100])
    s = s.replace(a, b, 1)

# ---------------- CSS ----------------
CSS = r'''
.btabs{display:flex;gap:6px;flex-wrap:wrap;margin:4px 0 16px;padding:5px;background:var(--soft);border-radius:18px}
.btabs button{border:0;background:none;border-radius:14px;padding:8px 13px;font:650 14px var(--text);color:var(--mute);display:flex;align-items:center;gap:6px;min-height:40px}
.btabs button.on{background:var(--panel);color:var(--ink);box-shadow:0 6px 16px -10px rgba(27,26,58,.5)}
.btabs button i{font-style:normal;font-size:11px;font-weight:700;padding:1px 7px;border-radius:999px;background:color-mix(in srgb,var(--lunch) 25%,transparent);color:light-dark(#8a4b00,var(--lunch))}
.btabs button i.full{background:color-mix(in srgb,var(--done) 18%,transparent);color:var(--done)}
.bpane{display:none}.bpane.on{display:block}
.bhint{font-size:14px;color:var(--mute);margin:-4px 0 14px;padding:10px 14px;border-radius:14px;background:color-mix(in srgb,var(--work) 6%,var(--panel))}
.qgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:14px}
.qgrid .wide{grid-column:1/-1}
.req{color:var(--warn);font-weight:700;margin-left:2px}
.f.miss input,.f.miss textarea,.f.miss select,.f.miss .seg label,.f.miss .qrows{border-color:var(--warn)!important}
.qrows{display:flex;flex-direction:column;gap:8px;border:2px dashed var(--line);border-radius:16px;padding:10px}
.qrow{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px}
.qrow input,.qrow select{min-height:40px;padding:7px 10px;font-size:15px}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chips label{display:flex;align-items:center;gap:6px;border:2px solid var(--line);border-radius:999px;padding:6px 12px;font-size:14px;font-weight:600;cursor:pointer;background:var(--panel)}
.chips label:has(input:checked){border-color:var(--work);background:color-mix(in srgb,var(--work) 9%,var(--panel))}
.chips input{accent-color:var(--work);width:16px;height:16px;margin:0}
.seg.h3 label:has(input[value="On track"]:checked){background:var(--tea);border-color:var(--tea);color:#fff}
.seg.h3 label:has(input[value="At risk"]:checked){background:var(--lunch);border-color:var(--lunch);color:#3a2200}
.seg.h3 label:has(input[value="Off track"]:checked){background:var(--warn);border-color:var(--warn);color:#fff}
.meter{display:flex;align-items:center;gap:10px;font-size:13px;color:var(--mute);font-weight:600}
.meter .bar{flex:1;max-width:160px;height:8px;border-radius:99px;background:var(--soft);overflow:hidden}
.meter .bar i{display:block;height:100%;background:var(--work);border-radius:99px;transition:width .3s}
.meter.full .bar i{background:var(--done)}
.qsec{margin-top:18px;padding-top:14px;border-top:1px dashed var(--line)}
.qsec>h4{margin:0 0 10px;font-size:16px;display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap}
.hdot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px;vertical-align:0}
.hdot.ok{background:var(--tea)}.hdot.risk{background:var(--lunch)}.hdot.off{background:var(--warn)}
'''
rep('</style>\n<script>new MutationObserver', CSS + '</style>\n<script>new MutationObserver')

RCSS = r'''
.r-health{display:inline-block;font-size:12px;font-weight:700;padding:3px 10px;border-radius:999px;margin-left:8px;vertical-align:3px;font-family:var(--text,"Instrument Sans",system-ui,sans-serif)}
.r-health.ok{background:#14B8A61f;color:#0d8a7c}.r-health.risk{background:#FF9F1C26;color:#a35c00}.r-health.off{background:#F43F6E1f;color:#c4204d}
.r-tgt{font-size:12px;color:var(--r-mute);margin-top:4px}
.r-tgt b{color:var(--r-ink)}
.r-meter{height:5px;border-radius:9px;background:var(--r-soft);margin-top:6px;overflow:hidden}.r-meter i{display:block;height:100%;background:var(--r-acc);border-radius:9px}
.r-need{margin-top:22px;border-radius:16px;padding:16px 18px;background:#FF9F1C1a;border-left:4px solid #FF9F1C}
.r-need h4{margin:0 0 6px;font-size:16px}
.r-need ul,.r-list{margin:6px 0 0;padding-left:20px}.r-need li,.r-list li{margin:3px 0}
.r-grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin-top:12px}
.r-blk{background:var(--r-soft);border-radius:12px;padding:12px 14px;font-size:15px}
.r-blk b.t{display:block;font-size:13px;color:var(--r-mute);font-weight:600;margin-bottom:4px}
.r-blk p{margin:0;white-space:pre-wrap}
.r-ticks{display:flex;flex-wrap:wrap;gap:6px;margin-top:4px}.r-ticks span{font-size:13px;padding:3px 10px;border-radius:999px;background:#19B26B1a;color:#0f7f4c}
.r-links a{color:var(--r-acc);word-break:break-all}
.r-stat{display:flex;gap:18px;flex-wrap:wrap;margin-top:12px}.r-stat div{font-size:13px;color:var(--r-mute)}.r-stat b{display:block;font-size:20px;color:var(--r-ink);font-family:var(--display,"Bricolage Grotesque",system-ui,sans-serif)}
'''
rep('.r-foot{margin-top:26px;font-size:12px;color:var(--r-mute)}', '.r-foot{margin-top:26px;font-size:12px;color:var(--r-mute)}' + RCSS)

# ---------------- question definitions + engine ----------------
ENGINE = r'''/* ---------- questions ---------- */
const HEALTH=['On track','At risk','Off track'],HCLS={'On track':'ok','At risk':'risk','Off track':'off'};
const KPI_PICK=[['revenue','Revenue'],['conversions','Orders / leads'],['cr','Conversion rate'],['roas','ROAS'],['cpa','Cost per lead or sale'],['orgSessions','Organic traffic'],['gscClicks','Search clicks'],['psMobile','Site speed'],['followers','Social followers'],['top10','Keyword rankings']];
const BRIEF=[
 {id:'biz',t:'Business',hint:'Help every teammate understand the client before they touch anything.',q:[
  {k:'industry',l:'Industry',type:'select',o:['Fashion & apparel','Home & furniture','Beauty & wellness','Food & beverage','Electronics & gadgets','Health & medical','Education & courses','Real estate','B2B services','Travel & hospitality','Jewellery','Other'],req:1},
  {k:'offer',l:'What do they sell? Main products or services',type:'long',req:1,ph:'Top 3 products or services and their price range'},
  {k:'audience',l:'Who is the ideal customer?',type:'long',req:1,ph:'Age, location, interests, the problem we solve for them'},
  {k:'markets',l:'Markets or cities they serve',type:'text',ph:'e.g. All India, Mumbai + Pune, UAE'},
  {k:'usp',l:'Why do customers choose them over others?',type:'long',req:1},
  {k:'competitors',l:'Top competitors',type:'rows',max:3,f:[{k:'name',l:'Competitor'},{k:'url',l:'Website'}]},
  {k:'season',l:'Peak seasons and key dates',type:'text',ph:'e.g. Diwali, wedding season, end-of-season sale'},
  {k:'brand',l:'Brand tone and words to avoid',type:'long',ph:'e.g. Premium and warm; never say "cheap"'}]},
 {id:'goals',t:'Goals & targets',hint:'Targets let every report show how close we are, not just what changed.',q:[
  {k:'goal',l:'Main goal for the next 6 months',type:'select',o:['Grow online sales','Get more leads','Lower cost per lead or sale','Improve website experience','Grow organic traffic','Build brand awareness','Launch or rebuild the website'],req:1},
  {k:'success',l:'What would make this a great year for the client?',type:'long',req:1,ph:'In their own words, if possible'},
  {k:'t_rev',l:'Monthly revenue target',type:'money',only:'ecom',req:1},
  {k:'t_conv',l:'Monthly orders target',l2:'Monthly leads target',type:'num',req:1},
  {k:'t_cr',l:'Conversion rate target (%)',type:'num'},
  {k:'t_roas',l:'ROAS target',type:'num',only:'ecom',ph:'e.g. 4'},
  {k:'t_cpa',l:'Cost per lead target',type:'money',only:'lead'},
  {k:'t_org',l:'Monthly organic sessions target',type:'num'},
  {k:'adBudget',l:'Monthly ad budget',type:'money'},
  {k:'retainer',l:'Our monthly fee',type:'money'},
  {k:'focus',l:'KPIs the client cares about most',type:'multi',o:KPI_PICK.map(x=>x[1]),wide:1}]},
 {id:'access',t:'Access & tracking',hint:'Missing access is the most common reason work gets delayed.',q:[
  {k:'access',l:'Access we already have',type:'multi',o:['Website admin','Google Analytics 4','Google Tag Manager','Search Console','Google Ads','Meta Business Manager','Microsoft Clarity or Hotjar','Domain and hosting','Google Business Profile','Email marketing tool','Social media accounts'],wide:1,req:1},
  {k:'tracking',l:'Conversion tracking status',type:'select',o:['Working and tested','Partly set up','Not set up yet','Not sure'],req:1},
  {k:'pending',l:'Access still pending, and who will give it',type:'long'},
  {k:'trackNotes',l:'Tracking notes',type:'long',ph:'e.g. Purchase event fires twice on Shopify checkout'}]},
 {id:'base',t:'Starting point',hint:'Record these before changing anything. Every report will show progress since this point.',q:[
  {k:'b_month',l:'Baseline month',type:'month',req:1},
  {k:'b_sessions',l:'Monthly website sessions',type:'num',req:1},
  {k:'b_conv',l:'Monthly orders',l2:'Monthly leads',type:'num',req:1},
  {k:'b_rev',l:'Monthly revenue',type:'money',only:'ecom'},
  {k:'b_cr',l:'Conversion rate (%)',type:'num'},
  {k:'b_ps',l:'PageSpeed score, mobile',type:'num'},
  {k:'b_org',l:'Monthly organic sessions',type:'num'},
  {k:'b_roas',l:'ROAS',type:'num',only:'ecom'},
  {k:'b_cpa',l:'Cost per lead',type:'money',only:'lead'},
  {k:'b_issues',l:'Biggest problems found in our audit',type:'long',req:1,wide:1,ph:'One per line. These become the first month’s priorities.'}]},
 {id:'contact',t:'Contact & reporting',hint:'So reports reach the right person, the way they like.',q:[
  {k:'c_name',l:'Main contact name',type:'text',req:1},
  {k:'c_role',l:'Their role',type:'text',ph:'e.g. Founder, Marketing head'},
  {k:'c_email',l:'Email',type:'text'},
  {k:'c_phone',l:'Phone / WhatsApp',type:'text'},
  {k:'freq',l:'Reports they want',type:'select',o:['Monthly + quarterly review','Monthly only','Quarterly only'],req:1},
  {k:'channel',l:'How they like to receive reports',type:'select',o:['Email','WhatsApp','Call + email','Meeting']},
  {k:'meet',l:'Review meeting',type:'select',o:['Monthly call','Quarterly call','Only when needed']},
  {k:'cnotes',l:'Anything else the team should know',type:'long',wide:1}]}];
const COMMON_Q=[
 {k:'health',l:'How is this service doing?',type:'seg',o:HEALTH,req:1,wide:1},
 {k:'_notes',l:'What did we complete this month?',type:'long',req:1,wide:1,ph:'One item per line, e.g.\nRedesigned product page gallery\nAdded sticky add-to-cart on mobile'},
 {k:'impact',l:'What result or impact did it have?',type:'long',req:1,ph:'Numbers if possible, e.g. mobile add-to-cart up from 6% to 8%'},
 {k:'issues',l:'Problems, delays or blockers',type:'long',ph:'Write "None" if all clear'},
 {k:'clientNeeds',l:'What do we need from the client?',type:'long',ph:'Approvals, content, access, budget… or "Nothing"'},
 {k:'nextPlan',l:'Plan for next month',type:'long',req:1},
 {k:'links',l:'Links to include in the report',type:'long',ph:'One https link per line: Looker report, Figma, Loom video'},
 {k:'hours',l:'Hours spent (internal)',type:'num'}];
const SPEC_Q={
 cro:[{k:'pages',l:'Pages or flows we changed',type:'long'},
  {k:'tests',l:'A/B tests',type:'rows',max:4,wide:1,f:[{k:'name',l:'Test'},{k:'result',l:'Result'},{k:'status',l:'Status',o:['Running','Won','Lost','No clear winner']}]},
  {k:'insights',l:'What heatmaps or recordings showed',type:'long'}],
 dev:[{k:'features',l:'Features shipped',type:'long'},{k:'bugs',l:'Bugs fixed',type:'long'},{k:'speedWork',l:'Speed improvements made',type:'long'},
  {k:'maint',l:'Maintenance done this month',type:'multi',wide:1,req:1,o:['Backup taken','Plugins / apps updated','Security scan','Uptime checked','Forms tested','Checkout tested','Broken links checked']}],
 seo:[{k:'content',l:'Content published (titles or links)',type:'long'},{k:'posts',l:'Social posts published',type:'num'},{k:'backlinks',l:'New backlinks earned',type:'num'},
  {k:'kwWins',l:'Keyword wins and drops',type:'long',ph:'e.g. "sofa sets mumbai" 14 → 6'},{k:'tech',l:'Technical SEO fixes',type:'long'},{k:'bestPost',l:'Best performing post and why',type:'long'}],
 ads:[{k:'campaigns',l:'Campaign changes',type:'rows',max:5,wide:1,f:[{k:'name',l:'Campaign'},{k:'platform',l:'Platform',o:['Google','Meta']},{k:'action',l:'Change',o:['Launched','Paused','Scaled up','Scaled down','Optimised']},{k:'note',l:'Why / result'}]},
  {k:'bestCamp',l:'Best campaign and why',type:'long',req:1},{k:'worstCamp',l:'Weakest campaign and what we are doing',type:'long'},
  {k:'creatives',l:'Creatives or audiences tested',type:'long'},{k:'budgetChange',l:'Budget changes and reason',type:'long'}]};
const SUM_Q=[
 {k:'overall',l:'Overall, how is this client doing?',type:'seg',o:HEALTH,req:1,wide:1},
 {k:'_hl',l:'Highlights and wins',type:'long',req:1,ph:'The 2–3 things the client should notice first'},
 {k:'_next',l:'Plan for next month',type:'long',req:1},
 {k:'clientReq',l:'What we need from the client',type:'long',ph:'Combined list; service requests are added to the report automatically'},
 {k:'risks',l:'Risks to flag',type:'long',ph:'e.g. Stock-outs during sale, tracking gap'},
 {k:'meeting',l:'Next review meeting',type:'text',ph:'e.g. 10 Dec, 4 pm call'}];
const qLabel=(q,c)=>c&&c.model==='lead'&&q.l2?q.l2:q.l;
const qOn=(q,model)=>!q.only||!model||q.only===model;
const filled=v=>Array.isArray(v)?v.length>0:v!=null&&String(v).trim()!=='';
const qMissing=(list,obj,model)=>list.filter(q=>q.req&&qOn(q,model)&&!filled(obj[q.k]));
function qField(pre,q,v,dis,c){const id=pre+q.k,L=esc(qLabel(q,c))+(q.req?'<span class="req" title="Required">*</span>':''),cls='f'+(q.wide||q.type==='long'&&q.wide?' wide':'')+(q.only?' q-'+q.only:''),D=dis?' disabled':'';
 if(q.type==='long')return`<div class="${cls}${q.wide?' wide':''}" data-q="${id}"><label for="${id}">${L}</label><textarea id="${id}" placeholder="${esc(q.ph||'')}"${D}>${esc(v||'')}</textarea></div>`;
 if(q.type==='select')return`<div class="${cls}" data-q="${id}"><label for="${id}">${L}</label><select id="${id}"${D}><option value="">Choose…</option>${q.o.map(o=>`<option${o===v?' selected':''}>${esc(o)}</option>`).join('')}</select></div>`;
 if(q.type==='seg')return`<div class="${cls} wide" data-q="${id}"><label>${L}</label><div class="seg h3">${q.o.map(o=>`<label><input type="radio" name="${id}" value="${esc(o)}"${o===v?' checked':''}${D}>${esc(o)}</label>`).join('')}</div></div>`;
 if(q.type==='multi'){const a=Array.isArray(v)?v:[];return`<div class="${cls} wide" data-q="${id}"><label>${L}</label><div class="chips">${q.o.map(o=>`<label><input type="checkbox" name="${id}" value="${esc(o)}"${a.includes(o)?' checked':''}${D}>${esc(o)}</label>`).join('')}</div></div>`}
 if(q.type==='rows'){const a=Array.isArray(v)?v:[];let r='';for(let i=0;i<q.max;i++){const row=a[i]||{};r+=`<div class="qrow">${q.f.map(f=>f.o?`<select id="${id}_${i}_${f.k}" aria-label="${esc(f.l)}"${D}><option value="">${esc(f.l)}…</option>${f.o.map(o=>`<option${o===row[f.k]?' selected':''}>${esc(o)}</option>`).join('')}</select>`:`<input type="text" id="${id}_${i}_${f.k}" placeholder="${esc(f.l)}" value="${esc(row[f.k]||'')}" aria-label="${esc(f.l)}"${D}>`).join('')}</div>`}
  return`<div class="${cls} wide" data-q="${id}"><label>${L}</label><div class="qrows">${r}</div></div>`}
 const unit=q.type==='money'&&c?' ('+esc(c.currency)+')':'',it=q.type==='month'?'month':'text',im=q.type==='num'||q.type==='money'?' inputmode="decimal"':'';
 return`<div class="${cls}" data-q="${id}"><label for="${id}">${L}${unit}</label><input type="${it}" id="${id}"${im} placeholder="${esc(q.ph||'')}" value="${esc(v??'')}"${D}></div>`}
function qRead(pre,list){const o={};list.forEach(q=>{const id=pre+q.k;let v;
 if(q.type==='seg')v=(document.querySelector(`input[name="${id}"]:checked`)||{}).value||'';
 else if(q.type==='multi')v=[...document.querySelectorAll(`input[name="${id}"]:checked`)].map(i=>i.value);
 else if(q.type==='rows'){v=[];for(let i=0;i<q.max;i++){const row={};let any=0;q.f.forEach(f=>{const e=document.getElementById(`${id}_${i}_${f.k}`);const x=e?e.value.trim():'';if(x){row[f.k]=x;any=1}});if(any)v.push(row)}}
 else{const e=document.getElementById(id);if(!e)return;v=e.value.trim();if((q.type==='num'||q.type==='money')&&v!==''){const n=num(v);v=n==null?'':n}}
 if(filled(v))o[q.k]=v});return o}
function qMark(pre,list,obj,model){list.forEach(q=>{const w=document.querySelector(`[data-q="${pre+q.k}"]`);if(w)w.classList.toggle('miss',!!(q.req&&qOn(q,model)&&!filled(obj[q.k])))})}
const meter=(done,total,label)=>`<span class="meter${done>=total?' full':''}"><span class="bar"><i style="width:${total?Math.round(done/total*100):100}%"></i></span>${done} of ${total} ${label}</span>`;
const svcQs=s=>[...COMMON_Q,...(SPEC_Q[s]||[])];
const reqCount=(list,model)=>list.filter(q=>q.req&&qOn(q,model)).length;
const briefPct=c=>{const all=BRIEF.flatMap(x=>x.q),b=c.brief||{},t=reqCount(all,c.model);return t?Math.round((t-qMissing(all,b,c.model).length)/t*100):100};
const sheetAnswers=(cid,ym,s)=>{const sd=sdoc(cid,ym,s);return Object.assign({},sd&&sd.answers||{},{_notes:notesOf(cid,ym,s)})};
const lines=t=>String(t||'').split(/\n+/).map(x=>x.replace(/^[-•*]\s*/,'').trim()).filter(Boolean);

'''
rep('/* ---------- clients ---------- */', ENGINE + '/* ---------- clients ---------- */')

# ---------------- client form with brief tabs ----------------
rep('''function clientForm(c){c=c||{services:['cro','dev','seo','ads'],model:'ecom',currency:'INR',platform:'Shopify'};
 return `<div class="card" id="cform"><h3>${c.id?'Edit client':'Add a client'}</h3>
 <div class="grid">''','''function clientForm(c){c=c||{services:['cro','dev','seo','ads'],model:'ecom',currency:'INR',platform:'Shopify',brief:{}};const b=c.brief||{},tab=S.btab||'basics';
 const tabs=[['basics','Basics & team',null],...BRIEF.map(x=>[x.id,x.t,x])];
 const badge=x=>{if(!x)return'';const t=reqCount(x.q,c.model),m=qMissing(x.q,b,c.model).length;return t?`<i class="${m?'':'full'}">${m?m+' left':'✓'}</i>`:''};
 return `<div class="card" id="cform" data-model="${c.model==='lead'?'lead':'ecom'}"><h3><span>${c.id?'Edit client':'Add a client'}</span>${c.id?meter(Math.round(briefPct(c)),100,'% of brief done').replace(' of 100 ','').replace('% of brief','% of brief'):''}</h3>
 <div class="btabs" role="tablist">${tabs.map(([id,t,x])=>`<button type="button" data-a="btab" data-t="${id}" class="${id===tab?'on':''}" role="tab" aria-selected="${id===tab}">${t}${badge(x)}</button>`).join('')}</div>
 <div class="bpane${tab==='basics'?' on':''}" data-pane="basics">
 <div class="grid">''')
rep('''<p class="muted" style="margin:10px 0 0">The account manager writes the highlights and next month's plan, and marks the report ready for the client.</p>
 <div class="row" style="margin-top:18px;justify-content:flex-start"><button class="btn pri" data-a="saveClient"''','''<p class="muted" style="margin:10px 0 0">The account manager writes the highlights and next month's plan, and marks the report ready for the client.</p></div>
 ${BRIEF.map(x=>`<div class="bpane${tab===x.id?' on':''}" data-pane="${x.id}"><div class="bhint">${esc(x.hint)}</div><div class="qgrid">${x.q.map(q=>qField('b_',q,b[q.k],false,c)).join('')}</div></div>`).join('')}
 <div class="row" style="margin-top:18px;justify-content:flex-start"><button class="btn pri" data-a="saveClient"''')
rep('''<button class="btn" data-a="cancelClient">Cancel</button></div></div>`}''','''<button class="btn" data-a="cancelClient">Cancel</button>${tab!==tabs[tabs.length-1][0]?`<button class="btn" data-a="btabNext">Next: ${tabs[tabs.findIndex(t=>t[0]===tab)+1][1]} ›</button>`:''}<span class="muted">Save any time. Questions marked <span class="req">*</span> fill the report.</span></div></div>`}''')
# css for model-specific questions
rep('.bpane{display:none}.bpane.on{display:block}','.bpane{display:none}.bpane.on{display:block}\n#cform[data-model=ecom] .q-lead,#cform[data-model=lead] .q-ecom{display:none}')
# clients list: brief chip
rep('''<div class="muted">${esc(c.platform||'')} · ${c.model==='lead'?'Lead gen':'E-commerce'} · ${esc(c.currency||'')}</div></div></div></td>''','''<div class="muted">${esc(c.platform||'')} · ${c.model==='lead'?'Lead gen':'E-commerce'} · ${esc(c.currency||'')}</div>${briefPct(c)<100?`<span class="chip draft" style="margin-top:4px">Brief ${briefPct(c)}% done</span>`:'<span class="chip ready" style="margin-top:4px">Brief complete</span>'}</div></div></td>''')

# save client: include brief (merge so hidden tabs keep values)
rep('''  data.manager=data.manager||null;''','''  data.manager=data.manager||null;
  const old=id&&clients.find(x=>x.id===id),brief=Object.assign({},old&&old.brief||{});BRIEF.forEach(x=>x.q.forEach(q=>delete brief[q.k]));Object.assign(brief,qRead('b_',BRIEF.flatMap(x=>x.q)));data.brief=brief;''')
rep('''toast(id?'Client updated':'Welcome aboard, '+name+'!');render()}''','''const pct=briefPct({...data});toast((id?'Client saved':'Welcome aboard, '+name+'!')+(pct<100?` Brief is ${pct}% done.`:' Brief complete!'));if(pct===100&&!(old&&briefPct(old)===100))confetti(t);render()}''')
rep("else if(a==='cancelClient'){S.edit=null;render()}","""else if(a==='cancelClient'){S.edit=null;S.btab='basics';render()}
 else if(a==='btab'||a==='btabNext'){const order=['basics',...BRIEF.map(x=>x.id)];const nt=a==='btab'?t.dataset.t:order[Math.min(order.length-1,order.indexOf(S.btab||'basics')+1)];S.btab=nt;document.querySelectorAll('.bpane').forEach(p=>p.classList.toggle('on',p.dataset.pane===nt));document.querySelectorAll('.btabs button').forEach(b=>{b.classList.toggle('on',b.dataset.t===nt);b.setAttribute('aria-selected',b.dataset.t===nt)});const nb=$('[data-a=btabNext]');if(nb){const i=order.indexOf(nt);if(i>=order.length-1)nb.remove();else nb.textContent='Next: '+(i+1===1?BRIEF[0].t:BRIEF[i].t)+' ›'}$('#cform').scrollIntoView({behavior:'smooth',block:'start'})}""")
rep("else if(a==='newClient'){S.edit='new';","else if(a==='newClient'){S.edit='new';S.btab='basics';")
rep("else if(a==='editClient'){S.edit=id;","else if(a==='editClient'){S.edit=id;S.btab='basics';")
# model radio switch updates visible questions
rep("else if(t.name==='per'){S.period=t.value;render()}","else if(t.name==='per'){S.period=t.value;render()}\n else if(t.name==='c_model'){const f=$('#cform');if(f)f.dataset.model=t.value}")

# ---------------- loaders ----------------
rep("manager:x.manager||'',archived:x.archived}))},","manager:x.manager||'',archived:x.archived,brief:x.brief||{}}))},")
rep("notes:x.notes||'',done:x.done,updatedBy:x.updated_by","notes:x.notes||'',done:x.done,answers:x.answers||{},updatedBy:x.updated_by")
rep("status:x.status,updatedBy:x.updated_by","status:x.status,answers:x.answers||{},updatedBy:x.updated_by")

# ---------------- entry: monthly questions ----------------
rep('''   `</div><div class="calc" id="calc_${s}"></div><div class="f" style="margin-top:14px"><label for="n_${s}">What we did this month</label><textarea id="n_${s}" placeholder="e.g. Redesigned product page gallery, added sticky add-to-cart on mobile" ${dis}></textarea></div>
   <div class="seg" style="margin-top:14px"><label class="donebox"><input type="checkbox" id="d_${s}" ${dis}>My part is done for ${mLab(S.month)}</label></div></div>`}''',
'''   `</div><div class="calc" id="calc_${s}"></div>
   <div class="qsec"><h4><span>Monthly update</span><span id="m_${s}"></span></h4><div class="qgrid">${svcQs(s).map(q=>qField('q_'+s+'_',q,'',!ed,c)).join('')}</div></div>
   <div class="seg" style="margin-top:14px"><label class="donebox"><input type="checkbox" id="d_${s}" ${dis}>My part is done for ${mLab(S.month)}</label></div></div>`}''')
rep('''  <div class="f"><label for="f_hl">Highlights and wins</label><textarea id="f_hl" placeholder="e.g. Best revenue month this year; mobile conversion rate up after checkout redesign" ${dis2}></textarea></div>
  <div class="f"><label for="f_next">Plan for next month</label><textarea id="f_next" placeholder="e.g. Launch new collection landing page, test free-shipping banner" ${dis2}></textarea></div></div>''',
'''  ${SUM_Q.map(q=>qField('q_sum_',q,'',!es,c)).join('')}</div><div style="margin-top:10px" id="m_sum"></div>''')
rep('''<div class="card" data-s="sum" id="card_sum"><h3><span>Summary for the client</span>''','''<div class="card" data-s="sum" id="card_sum"><h3><span>Summary for the client</span>''')
rep('''<div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">
  ${SUM_Q''','''<div class="qgrid">
  ${SUM_Q''')
# fillForm: set answers
rep('''SK.forEach(s=>{const t=document.getElementById('n_'+s);if(t)t.value=notesOf(c.id,S.month,s);''','''SK.forEach(s=>{if((c.services||[]).includes(s))qSet('q_'+s+'_',svcQs(s),sheetAnswers(c.id,S.month,s));''')
rep('''$('#f_hl')&&($('#f_hl').value=e.highlights||'');$('#f_next')&&($('#f_next').value=e.next||'');''','''if($('#card_sum'))qSet('q_sum_',SUM_Q,Object.assign({},e.answers||{},{_hl:e.highlights||'',_next:e.next||''}));''')
rep('''dirty=false;liveCalc();savedLine()}''','''dirty=false;liveCalc();savedLine();meters()}
function qSet(pre,list,obj){list.forEach(q=>{const id=pre+q.k,v=obj[q.k];
 if(q.type==='seg'||q.type==='multi'){const a=Array.isArray(v)?v:[v];document.querySelectorAll(`input[name="${id}"]`).forEach(i=>i.checked=a.includes(i.value))}
 else if(q.type==='rows'){const a=Array.isArray(v)?v:[];for(let i=0;i<q.max;i++)q.f.forEach(f=>{const e=document.getElementById(`${id}_${i}_${f.k}`);if(e)e.value=(a[i]&&a[i][f.k])||''})}
 else{const e=document.getElementById(id);if(e)e.value=v??''}})}
function meters(){const c=curClient();if(!c)return;
 (c.services||[]).forEach(s=>{const el=document.getElementById('m_'+s);if(!el)return;const L=svcQs(s),o=qRead('q_'+s+'_',L),t=reqCount(L,c.model);el.innerHTML=meter(t-qMissing(L,o,c.model).length,t,'required answered')});
 const ms=$('#m_sum');if(ms){const o=qRead('q_sum_',SUM_Q),t=reqCount(SUM_Q);ms.innerHTML=meter(t-qMissing(SUM_Q,o).length,t,'required answered')}}''')
rep('''if(t.id&&t.id.startsWith('f_'))liveCalc()}});''','''if(t.id&&t.id.startsWith('f_'))liveCalc();meters()}});''')

# done gating on tick
rep('''else if(S.view==='entry'&&t.closest('#view')){dirty=true;if(t.checked&&(t.id.startsWith('d_')||t.value==='ready')){''','''else if(S.view==='entry'&&t.closest('#view')){dirty=true;meters();
  if(t.checked&&t.id.startsWith('d_')){const c=curClient(),sv=t.id.slice(2),L=svcQs(sv),o=qRead('q_'+sv+'_',L),miss=qMissing(L,o,c&&c.model);qMark('q_'+sv+'_',L,o,c&&c.model);if(miss.length){t.checked=false;toast('Answer these first: '+miss.map(q=>qLabel(q,c)).join(', '));const w=document.querySelector(`[data-q="q_${sv}_${miss[0].k}"]`);w&&w.scrollIntoView({behavior:'smooth',block:'center'});return}}
  if(t.checked&&t.name==='f_st'&&t.value==='ready'){const c=curClient(),o=qRead('q_sum_',SUM_Q),miss=qMissing(SUM_Q,o);qMark('q_sum_',SUM_Q,o);const open=(c.services||[]).filter(s=>!(document.getElementById('d_'+s)||{}).checked);
   if(miss.length||open.length){document.querySelector('input[name=f_st][value=draft]').checked=true;toast(open.length?'Waiting for: '+open.map(s=>SVC[s]).join(', ')+'. Each part must be marked done first.':'Answer these first: '+miss.map(q=>q.l).join(', '));return}}
  if(t.checked&&(t.id.startsWith('d_')||t.value==='ready')){''')

# save: answers
rep('''let m=readSvc(s);const notes=(document.getElementById('n_'+s)||{}).value||'',done=!!(document.getElementById('d_'+s)||{}).checked;
   const base=old?{m:old.m||{},notes:old.notes||'',done:!!old.done}:(()=>{const e=ent(c.id,S.month),lm={};BASE.forEach(d=>{if(d.s===s&&e&&e.m&&e.m[d.k]!=null)lm[d.k]=e.m[d.k]});return{m:lm,notes:(e&&e.notes&&e.notes[s])||'',done:false}})();
   const changed=JSON.stringify(base.m)!==JSON.stringify(m)||base.notes!==notes.trim()||base.done!==done;
   if(!changed||(!old&&!Object.keys(m).length&&!notes.trim()&&!done))continue;
   if(done&&!base.done)party=1;await must(sb.from('report_sheets').upsert({client_id:c.id,month:S.month,service:s,metrics:m,notes:notes.trim(),done}));n++}''',
'''let m=readSvc(s);const ans=qRead('q_'+s+'_',svcQs(s)),notes=ans._notes||'';delete ans._notes;let done=!!(document.getElementById('d_'+s)||{}).checked;
   if(done&&qMissing(svcQs(s),{...ans,_notes:notes},c.model).length)done=false;
   const base=old?{m:old.m||{},notes:old.notes||'',done:!!old.done,a:old.answers||{}}:{m:{},notes:'',done:false,a:{}};
   const changed=JSON.stringify(base.m)!==JSON.stringify(m)||base.notes!==notes||base.done!==done||JSON.stringify(base.a)!==JSON.stringify(ans);
   if(!changed||(!old&&!Object.keys(m).length&&!notes&&!done&&!Object.keys(ans).length))continue;
   if(done&&!base.done)party=1;await must(sb.from('report_sheets').upsert({client_id:c.id,month:S.month,service:s,metrics:m,notes,done,answers:ans}));n++}''')
rep('''if(canSum(c)){const e=ent(c.id,S.month)||{},hl=$('#f_hl').value.trim(),nx=$('#f_next').value.trim(),st=(document.querySelector('input[name=f_st]:checked')||{}).value||'draft';
   if((e.highlights||'')!==hl||(e.next||'')!==nx||(e.status||'draft')!==st){''','''if(canSum(c)){const e=ent(c.id,S.month)||{},sa=qRead('q_sum_',SUM_Q),hl=sa._hl||'',nx=sa._next||'';delete sa._hl;delete sa._next;let st=(document.querySelector('input[name=f_st]:checked')||{}).value||'draft';
   if(st==='ready'&&qMissing(SUM_Q,{...sa,_hl:hl,_next:nx}).length)st='draft';
   if((e.highlights||'')!==hl||(e.next||'')!==nx||(e.status||'draft')!==st||JSON.stringify(e.answers||{})!==JSON.stringify(sa)){''')
rep('''await must(sb.from('report_summaries').upsert({client_id:c.id,month:S.month,highlights:hl,next_plan:nx,status:st}));''','''await must(sb.from('report_summaries').upsert({client_id:c.id,month:S.month,highlights:hl,next_plan:nx,status:st,answers:sa}));''')

# status counts as in progress when answers exist
rep('''const md=monthData(c.id,ym),has=(md&&BASE.some(d=>d.s===s&&md.m[d.k]!=null))||notesOf(c.id,ym,s);''','''const md=monthData(c.id,ym),has=(md&&BASE.some(d=>d.s===s&&md.m[d.k]!=null))||notesOf(c.id,ym,s)||(sd&&sd.answers&&Object.keys(sd.answers).length);''')

open(P, 'w').write(s)
print('patched part 1')
