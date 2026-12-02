"""One-off patch: adds the Ads team's onboarding questions, products, audience and compliance to the client brief."""
import sys
P = 'web/index.html'
s = open(P).read()
def rep(a, b):
    global s
    if a not in s:
        sys.exit('MISSING: ' + a[:100])
    s = s.replace(a, b, 1)

YN = "['Yes','No','Not sure']"
# --- Business: location + audience detail
rep('''  {k:'markets',l:'Markets or cities they serve',type:'text',ph:'e.g. All India, Mumbai + Pune, UAE'},''','''  {k:'country',l:'Main country we target',type:'text',req:1,ph:'e.g. Netherlands, India'},
  {k:'otherCountries',l:'Other countries to target',type:'text',ph:'e.g. Belgium, Germany, or "None for now"'},
  {k:'geo',l:'Whole country or specific cities / regions?',type:'select',o:['Whole country','Specific cities or regions'],req:1},
  {k:'regions',l:'Which cities or regions?',type:'text',ph:'Only if specific'},
  {k:'ages',l:'Main age groups',type:'multi',o:['18–24','25–34','35–44','45–54','55+'],req:1},
  {k:'personas',l:'Do they have customer data or buyer personas we can use?',type:'select',o:['Yes, they will share it','Yes, but not shared yet','No']},''')
rep('''  {k:'usp',l:'Why do customers choose them over others?',type:'long',req:1},''','''  {k:'usp',l:'What makes them different from competitors?',type:'long',req:1},''')

# --- new tabs after goals
NEW = r''' {id:'products',t:'Products & offers',hint:'Confirm best-sellers with real sales data, not just what the website shows as "best selling".',q:[
  {k:'priority',l:'Products or services to prioritise',type:'long',req:1,ph:'One per line'},
  {k:'topSellers',l:'Top 5–10 best sellers (from actual sales data)',type:'long',req:1,ph:'One per line, ideally with monthly units or revenue'},
  {k:'salesConfirmed',l:'Best-seller list confirmed with the client’s sales data?',type:'select',o:['Yes, confirmed','Not yet: using the website list for now'],req:1},
  {k:'avoid',l:'Products we should NOT advertise',type:'long',ph:'Low stock, low margin, discontinued… or "None"'},
  {k:'seasonalProducts',l:'Products with seasonal demand',type:'long'},
  {k:'firstDiscount',l:'First-time customer discount?',type:'select',o:['Yes','No','Planning one']},
  {k:'offers',l:'Current offers, bundles or free-shipping rules',type:'long'}]},
 {id:'ads',t:'Ads setup',svc:'ads',hint:'Shown because this client has Google & Meta Ads. Answers come from the Ads team’s onboarding checklist.',q:[
  {k:'adsGoal',l:'Main focus for ads',type:'select',o:['Online sales','Brand awareness','Both','Leads'],req:1},
  {k:'adsGoals',l:'Business goals and expectations from Google and Meta Ads',type:'long',req:1,wide:1},
  {k:'budgetGoogle',l:'Monthly Google Ads budget',type:'money',req:1},
  {k:'budgetMeta',l:'Monthly Meta Ads budget',type:'money',req:1},
  {k:'budgetFlex',l:'Is the budget fixed?',type:'select',o:['Fixed','Can increase if results are good','Flexible month to month'],req:1},
  {k:'history',l:'Past campaign performance reports available?',type:'select',o:['Yes, shared with us','Yes, not shared yet','No past campaigns'],req:1},
  {k:'gAds',l:'Google Ads account',type:'select',o:['Yes, active','Yes, but paused','No, we will create it'],req:1},
  {k:'gmc',l:'Google Merchant Center',type:'select',o:['Yes, active','Yes, with errors / suspended','No','Not needed (no products)'],req:1},
  {k:'gtm',l:'Google Tag Manager access',type:'select',o:YN,req:1},
  {k:'metaBM',l:'Meta Business Manager',type:'select',o:YN,req:1},
  {k:'fbIg',l:'Facebook page and Instagram business account connected?',type:'select',o:YN,req:1},
  {k:'pixel',l:'Meta Pixel installed on the website?',type:'select',o:YN,req:1},
  {k:'capi',l:'Conversion API (CAPI) configured?',type:'select',o:YN,req:1},
  {k:'pastMeta',l:'Run Facebook / Instagram sales campaigns before?',type:'select',o:YN},
  {k:'audiences',l:'Customer lists or website visitor data for retargeting?',type:'select',o:['Yes, customer list','Yes, website visitors only','Both','No']},
  {k:'creatives',l:'Creatives available',type:'multi',o:['Product images','Lifestyle photos','Videos','Reels','Customer testimonials','UGC','Brand guidelines'],wide:1},
  {k:'adsNotes',l:'Anything else from the ads kick-off',type:'long',wide:1}]},
 {id:'compliance',t:'Compliance',hint:'Very important for health, wellness, herbal, supplement, beauty, finance and alcohol brands. Google and Meta reject ads with risky claims.',q:[
  {k:'regulated',l:'Does the client sell health, wellness, herbal, supplement, finance or other sensitive products?',type:'select',o:['Yes','No'],req:1},
  {k:'claimsApproved',l:'Approved product descriptions and ad claims for each product?',type:'select',o:['Yes, documented','Partly','No']},
  {k:'docs',l:'Documents supporting ingredients, quality and certifications?',type:'select',o:['Yes, shared with us','Yes, not shared yet','No']},
  {k:'claimsAvoid',l:'Claims or health statements we must avoid',type:'long',wide:1,ph:'e.g. "cures", "treats", before/after promises, medical comparisons'},
  {k:'policyHistory',l:'Have any products or past ads faced Google or Meta policy restrictions?',type:'long',wide:1,ph:'Which product, which platform, what happened'}]},
'''
rep(''' {id:'access',t:'Access & tracking',''', NEW + ''' {id:'access',t:'Access & tracking',''')

# --- service-dependent sections: completeness + visibility
rep('''const briefPct=c=>{const all=BRIEF.flatMap(x=>x.q),b=c.brief||{},t=reqCount(all,c.model);''','''const briefSecs=c=>BRIEF.filter(x=>!x.svc||(c.services||[]).includes(x.svc));
const briefPct=c=>{const all=briefSecs(c).flatMap(x=>x.q),b=c.brief||{},t=reqCount(all,c.model);''')
rep('''const tabs=[['basics','Basics & team',null],...BRIEF.map(x=>[x.id,x.t,x])];''','''const tabs=[['basics','Basics & team',null],...BRIEF.map(x=>[x.id,x.t,x])],svcs=c.services||[];''')
rep('''<button type="button" data-a="btab" data-t="${id}" class="${id===tab?'on':''}"''','''<button type="button" data-a="btab" data-t="${id}" ${x&&x.svc?`data-svc="${x.svc}"`:''} class="${id===tab?'on':''}"''')
rep('''return `<div class="card" id="cform" data-model="${c.model==='lead'?'lead':'ecom'}">''','''return `<div class="card${svcs.map(v=>' has-'+v).join('')}" id="cform" data-model="${c.model==='lead'?'lead':'ecom'}">''')
rep('''#cform[data-model=ecom] .q-lead,#cform[data-model=lead] .q-ecom{display:none}''','''#cform[data-model=ecom] .q-lead,#cform[data-model=lead] .q-ecom{display:none}
#cform:not(.has-ads) [data-svc=ads]{display:none}''')
rep('''else if(t.name==='c_model'){const f=$('#cform');if(f)f.dataset.model=t.value}''','''else if(t.name==='c_model'){const f=$('#cform');if(f)f.dataset.model=t.value}
 else if(t.name==='c_svc'){const f=$('#cform');if(f)f.classList.toggle('has-'+t.value,t.checked)}''')
# tab-next should skip hidden service tabs
rep('''const order=['basics',...BRIEF.map(x=>x.id)];''','''const svcOn=new Set([...document.querySelectorAll('input[name=c_svc]:checked')].map(i=>i.value)),order=['basics',...BRIEF.filter(x=>!x.svc||svcOn.has(x.svc)).map(x=>x.id)];''')
rep('''if(nb){const i=order.indexOf(nt);if(i>=order.length-1)nb.remove();else nb.textContent='Next: '+(i+1===1?BRIEF[0].t:BRIEF[i].t)+' ›'}''','''if(nb){const i=order.indexOf(nt);if(i>=order.length-1)nb.remove();else nb.textContent='Next: '+BRIEF.find(x=>x.id===order[i+1]).t+' ›'}''')
rep('''${tab!==tabs[tabs.length-1][0]?`<button class="btn" data-a="btabNext">Next: ${tabs[tabs.findIndex(t=>t[0]===tab)+1][1]} ›</button>`:''}''','''${(()=>{const vis=tabs.filter(t=>!t[2]||!t[2].svc||svcs.includes(t[2].svc)),i=vis.findIndex(t=>t[0]===tab);return i>=0&&i<vis.length-1?`<button class="btn" data-a="btabNext">Next: ${vis[i+1][1]} ›</button>`:''})()}''')

# --- show compliance + ads context on the ads card and in entry header
rep('''const sdn=sdoc(c.id,S.month,s);h+=`<div class="card''','''const sdn=sdoc(c.id,S.month,s);const BB=c.brief||{},warn=s==='ads'&&(BB.claimsAvoid||BB.regulated==='Yes')?`<div class="note" style="margin:0 0 12px"><b>Compliance:</b> ${BB.regulated==='Yes'?'Sensitive product category. ':''}${BB.claimsAvoid?'Avoid: '+esc(BB.claimsAvoid):'Check claims before launching ads.'}${BB.avoid?'<br><b>Do not advertise:</b> '+esc(BB.avoid):''}</div>`:'';h+=`<div class="card''')
rep('''${!ed&&canWrite?`<p class="muted" style="margin:-4px 0 10px">Read-only: this part belongs to the responsible person.</p>`:''}<div class="grid">''','''${!ed&&canWrite?`<p class="muted" style="margin:-4px 0 10px">Read-only: this part belongs to the responsible person.</p>`:''}${warn}<div class="grid">''')

# --- brief summary panel for any teammate (read-only view of the brief)
rep('''${ctx.length?`<p class="muted" style="margin:6px 0 0"><b style="color:var(--ink)">Keep in mind:</b> ${esc(ctx.join(' · '))}</p>`:''}''','''${ctx.length?`<p class="muted" style="margin:6px 0 0"><b style="color:var(--ink)">Keep in mind:</b> ${esc(ctx.join(' · '))}</p>`:''}<details class="briefview" style="margin-top:8px"><summary>View client brief (${briefPct(c)}% complete)</summary>${briefSecs(c).map(x=>{const rows=x.q.filter(q=>qOn(q,c.model)&&filled(B[q.k]));return rows.length?`<div class="sub">${esc(x.t)}</div><dl>${rows.map(q=>{let v=B[q.k];if(q.type==='rows')v=v.map(r=>Object.values(r).join(' · ')).join('; ');else if(Array.isArray(v))v=v.join(', ');else if(q.type==='money')v=fmt(num(v),'m',c.currency);return`<dt>${esc(qLabel(q,c))}</dt><dd>${esc(v)}</dd>`}).join('')}</dl>`:''}).join('')||'<p class="muted">No brief yet. An admin can fill it in from Clients → Edit.</p>'}</details>''')
rep('''.hdot{display:inline-block;''','''.briefview summary{cursor:pointer;font-weight:650;color:var(--work);font-size:14px}
.briefview dl{display:grid;grid-template-columns:minmax(140px,240px) minmax(0,1fr);gap:4px 14px;margin:4px 0 0;font-size:14px}
.briefview dt{color:var(--mute)}.briefview dd{margin:0;white-space:pre-wrap}
@media(max-width:600px){.briefview dl{grid-template-columns:minmax(0,1fr)}.briefview dd{margin-bottom:6px}}
.hdot{display:inline-block;''')

open(P, 'w').write(s)
print('patched ads brief')
