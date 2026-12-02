"""One-off patch: six separate services (Conversion, Development, SEO, Social, Google Ads, Meta Ads) with scope options."""
import sys, re
P = 'web/index.html'
s = open(P).read()
def rep(a, b, count=1):
    global s
    if a not in s:
        sys.exit('MISSING: ' + a[:110])
    s = s.replace(a, b, count)

# ---------- colours ----------
rep('.card[data-s=seo]{--sc:var(--tea)}.card[data-s=ads]{--sc:var(--lunch)}', '.card[data-s=seo]{--sc:var(--tea)}.card[data-s=social]{--sc:var(--warn)}.card[data-s=gads]{--sc:var(--lunch)}.card[data-s=meta]{--sc:#8A62C9}')
rep('.sdot.seo{background:var(--tea)}.sdot.ads{background:var(--lunch)}', '.sdot.seo{background:var(--tea)}.sdot.social{background:var(--warn)}.sdot.gads{background:var(--lunch)}.sdot.meta{background:#8A62C9}')

# ---------- services, groups, scope ----------
rep("const SVC={cro:'Conversion (UX/UI)',dev:'Features & speed',seo:'SEO & social',ads:'Google & Meta Ads'};",
"""const SVC={cro:'Conversion (UX/UI)',dev:'Development & speed',seo:'SEO',social:'Social media',gads:'Google Ads',meta:'Meta Ads'};
const GROUPS=[['Website',['cro','dev'],'Make the site convert better and run faster'],['Traffic',['seo','social'],'Grow organic visitors and audience'],['Paid ads',['gads','meta'],'Pick only the platforms this client runs']];
const SCOPE={cro:['UX audit','A/B testing','Landing pages','Checkout / form optimisation','UI redesign','Heatmaps & recordings'],
 dev:['Website maintenance','New features','Speed optimisation','Bug fixes','Migration / rebuild','Tracking setup'],
 seo:['Technical SEO','On-page SEO','Content & blogs','Local SEO (Google Business Profile)','Link building','Product / collection SEO'],
 social:['Instagram','Facebook','LinkedIn','YouTube','Pinterest','TikTok','Content creation','Community management'],
 gads:['Search','Shopping','Performance Max','YouTube / video','Display','Demand Gen','Remarketing'],
 meta:['Facebook','Instagram','Catalog / Advantage+ shopping','Lead forms','Retargeting','Reels / video','Awareness']};""")

# ---------- metrics ----------
for k in ['socReach','socEng','followers','socSessions']:
    s = re.sub(r"(\{k:'%s',[^}]*?s:)'seo'" % k, r"\1'social'", s, count=1)
s = re.sub(r"(\{k:'g(?:Spend|Clicks|Impr|Conv|Value)',[^}]*?s:)'ads'", r"\1'gads'", s)
s = re.sub(r"(\{k:'m(?:Spend|Clicks|Impr|Conv|Value)',[^}]*?s:)'ads'", r"\1'meta'", s)
rep("{k:'socReach',l:'Social reach',s:'social',u:'n',a:'sum',b:1,g:'Social media'},", "{k:'socReach',l:'Social reach',s:'social',u:'n',a:'sum',b:1,g:'Audience'},")
s = s.replace("g:'Social media'}", "g:'Audience'}")
rep("{k:'mSpend',l:'Meta Ads spend',s:'meta',u:'m',a:'sum',b:0,g:'Meta Ads'},", "{k:'mSpend',l:'Meta Ads spend',s:'meta',u:'m',a:'sum',b:0,g:'Meta Ads'},\n {k:'mReach',l:'Meta Ads reach',s:'meta',u:'n',a:'sum',b:1,g:'Meta Ads'},")
s = re.sub(r"(\{k:'[gm](?:Cpc|Ctr)',[^}]*?s:)'ads'", lambda m: m.group(1) + ("'gads'" if "k:'g" in m.group(0) else "'meta'"), s)
rep("{k:'mCtr',l:'Meta Ads CTR',s:'meta'", "{k:'gRoas',l:'Google Ads ROAS',s:'gads',u:'x',b:1,only:'ecom',c:o=>div(o.gValue,o.gSpend),after:'gValue'},\n {k:'gCpa',l:'Google Ads cost per conversion',l2:'Google Ads cost per lead',s:'gads',u:'m',b:-1,c:o=>div(o.gSpend,o.gConv),after:'gValue'},\n {k:'mRoas',l:'Meta Ads ROAS',s:'meta',u:'x',b:1,only:'ecom',c:o=>div(o.mValue,o.mSpend),after:'mValue'},\n {k:'mCpa',l:'Meta Ads cost per conversion',l2:'Meta Ads cost per lead',s:'meta',u:'m',b:-1,c:o=>div(o.mSpend,o.mConv),after:'mValue'},\n {k:'mFreq',l:'Meta Ads frequency',s:'meta',u:'d',b:0,c:o=>div(o.mImpr,o.mReach),after:'mValue'},\n {k:'mCtr',l:'Meta Ads CTR',s:'meta'")
rep("const applies=(d,c)=>c&&(c.services||[]).includes(d.s)&&(!d.only||d.only===c.model);",
    "const applies=(d,c)=>{if(!c)return false;const sv=c.services||[];const on=d.s==='ads'?(sv.includes('gads')||sv.includes('meta')):sv.includes(d.s);return on&&(!d.only||d.only===c.model)};")
rep("sv.includes('ads')?'adConv'", "(sv.includes('gads')||sv.includes('meta'))?'adConv'")
# blended labels only when both
rep("{k:'roas',l:'Blended ROAS',", "{k:'roas',l:'Ad ROAS',")
rep("{k:'cpa',l:'Blended cost per conversion',l2:'Blended cost per lead',", "{k:'cpa',l:'Ad cost per conversion',l2:'Ad cost per lead',")

# ---------- brief: ads sections split ----------
i = s.index(" {id:'ads',t:'Ads setup',svc:'ads'")
j = s.index(" {id:'compliance',", i)
ADS = r''' {id:'adsgoal',t:'Ads goals & budget',svc:['gads','meta'],hint:'Shown because this client runs paid ads. From the Ads team’s kick-off checklist.',q:[
  {k:'adsGoal',l:'Main focus for ads',type:'select',o:['Online sales','Leads','Brand awareness','Sales + awareness'],req:1},
  {k:'adsGoals',l:'Business goals and expectations from ads',type:'long',req:1,wide:1},
  {k:'budgetFlex',l:'Is the budget fixed?',type:'select',o:['Fixed','Can increase if results are good','Flexible month to month'],req:1},
  {k:'history',l:'Past campaign performance reports available?',type:'select',o:['Yes, shared with us','Yes, not shared yet','No past campaigns'],req:1},
  {k:'audiences',l:'Customer lists or website visitor data for retargeting?',type:'select',o:['Yes, customer list','Yes, website visitors only','Both','No']},
  {k:'creatives',l:'Creatives available',type:'multi',o:['Product images','Lifestyle photos','Videos','Reels','Customer testimonials','UGC','Brand guidelines'],wide:1},
  {k:'adsNotes',l:'Anything else from the ads kick-off',type:'long',wide:1}]},
 {id:'google',t:'Google Ads setup',svc:['gads'],hint:'Only shown when the client has Google Ads.',q:[
  {k:'budgetGoogle',l:'Monthly Google Ads budget',type:'money',req:1},
  {k:'gAds',l:'Google Ads account',type:'select',o:['Yes, active','Yes, but paused','No, we will create it'],req:1},
  {k:'gmc',l:'Google Merchant Center',type:'select',o:['Yes, active','Yes, with errors / suspended','No','Not needed (no products)'],req:1},
  {k:'gtm',l:'Google Tag Manager access',type:'select',o:YN,req:1},
  {k:'gConvSetup',l:'How are Google Ads conversions tracked?',type:'select',o:['Google tag / GTM','Imported from GA4','Enhanced conversions on','Not set up','Not sure'],req:1},
  {k:'gHistory',l:'Ran Google Ads before? What worked or failed?',type:'long',wide:1},
  {k:'gKeywords',l:'Must-have keywords or brand terms to protect',type:'long',wide:1}]},
 {id:'metaSetup',t:'Meta Ads setup',svc:['meta'],hint:'Only shown when the client has Meta Ads (Facebook and Instagram).',q:[
  {k:'budgetMeta',l:'Monthly Meta Ads budget',type:'money',req:1},
  {k:'metaBM',l:'Meta Business Manager',type:'select',o:YN,req:1},
  {k:'fbIg',l:'Facebook page and Instagram business account connected?',type:'select',o:YN,req:1},
  {k:'pixel',l:'Meta Pixel installed on the website?',type:'select',o:YN,req:1},
  {k:'capi',l:'Conversion API (CAPI) configured?',type:'select',o:YN,req:1},
  {k:'catalog',l:'Product catalog connected to Meta?',type:'select',o:['Yes','No','Not needed']},
  {k:'pastMeta',l:'Run Facebook / Instagram sales campaigns before?',type:'select',o:YN},
  {k:'metaHistory',l:'What worked or failed in past Meta campaigns?',type:'long',wide:1}]},
'''
s = s[:i] + ADS + s[j:]

rep("const briefSecs=c=>BRIEF.filter(x=>!x.svc||(c.services||[]).includes(x.svc));", "const briefSecs=c=>BRIEF.filter(x=>!x.svc||x.svc.some(v=>(c.services||[]).includes(v)));")
rep('''${x&&x.svc?`data-svc="${x.svc}"`:''}''', '''${x&&x.svc?`data-svc="${x.svc.join(' ')}"${x.svc.some(v=>svcs.includes(v))?'':' hidden'}`:''}''')
rep('#cform:not(.has-ads) [data-svc=ads]{display:none}\n', '')
rep("else if(t.name==='c_svc'){const f=$('#cform');if(f)f.classList.toggle('has-'+t.value,t.checked)}",
    "else if(t.name==='c_svc'){const f=$('#cform');if(f){const on=new Set([...document.querySelectorAll('input[name=c_svc]:checked')].map(i=>i.value));document.querySelectorAll('.btabs [data-svc]').forEach(b=>b.hidden=!b.dataset.svc.split(' ').some(v=>on.has(v)))}}")
rep("BRIEF.filter(x=>!x.svc||svcOn.has(x.svc))", "BRIEF.filter(x=>!x.svc||x.svc.some(v=>svcOn.has(v)))")
rep("const vis=tabs.filter(t=>!t[2]||!t[2].svc||svcs.includes(t[2].svc))", "const vis=tabs.filter(t=>!t[2]||!t[2].svc||t[2].svc.some(v=>svcs.includes(v)))")
rep("return `<div class=\"card${svcs.map(v=>' has-'+v).join('')}\" id=\"cform\"", "return `<div class=\"card\" id=\"cform\"")

# ---------- form: grouped services with scope ----------
rep('''function clientForm(c){c=c||{services:['cro','dev','seo','ads'],''', '''function clientForm(c){c=c||{services:[],''')
rep('''<div class="assign">${SK.map(s=>`<label class="chk"><input type="checkbox" name="c_svc" value="${s}"${(c.services||[]).includes(s)?' checked':''}>${SVC[s]}</label>${personSelect('c_as_'+s,assignee(c,s),'Unassigned')}`).join('')}
 <span class="chk" style="border:0;padding-left:2px">Account manager</span>${personSelect('c_mgr',c.manager||'','No manager (an admin reviews)')}</div>''',
'''${GROUPS.map(([g,list,hint])=>`<div class="sgroup"><div class="sgh"><b>${g}</b><span class="muted">${hint}</span></div>${list.map(s=>{const on=(c.services||[]).includes(s),sc=((b.scope||{})[s])||[];return`<div class="svcrow"><div class="assign"><label class="chk"><input type="checkbox" name="c_svc" value="${s}"${on?' checked':''}><span class="sdot ${s}"></span>${SVC[s]}</label>${personSelect('c_as_'+s,assignee(c,s),'Who is responsible?')}</div><div class="scopes"><span class="muted">What's included:</span><div class="chips">${SCOPE[s].map(o=>`<label><input type="checkbox" name="c_scope_${s}" value="${esc(o)}"${sc.includes(o)?' checked':''}>${esc(o)}</label>`).join('')}</div></div></div>`}).join('')}</div>`).join('')}
 <div class="assign" style="margin-top:14px"><span class="chk" style="border:0;padding-left:2px">Account manager</span>${personSelect('c_mgr',c.manager||'','No manager (an admin reviews)')}</div>''')
rep('''.chk:has(input:checked){''', '''.sgroup{border:1px solid var(--line);border-radius:18px;padding:12px 14px;margin-top:10px}
.sgh{display:flex;gap:10px;align-items:baseline;flex-wrap:wrap;margin-bottom:8px}.sgh b{font:700 15px var(--display)}
.svcrow{margin-top:8px}.svcrow .scopes{display:flex;flex-direction:column;gap:6px;margin:8px 0 4px 4px;padding-left:14px;border-left:3px solid var(--line)}
.svcrow:not(:has(input[name=c_svc]:checked)) .scopes{display:none}
.svcrow:not(:has(input[name=c_svc]:checked)) select{opacity:.5}
.chk:has(input:checked){''')
# save scope + validation
rep('''  const services=[...document.querySelectorAll('input[name=c_svc]:checked')]''', '''  if(!document.querySelector('input[name=c_svc]:checked')){toast('Pick at least one service for this client');S.btab='basics';document.querySelector('[data-a=btab][data-t=basics]').click();return}
  const services=[...document.querySelectorAll('input[name=c_svc]:checked')]''')
rep('''Object.assign(brief,qRead('b_',BRIEF.flatMap(x=>x.q)));data.brief=brief;''', '''Object.assign(brief,qRead('b_',BRIEF.flatMap(x=>x.q)));const scope={};services.forEach(v=>{const a=[...document.querySelectorAll(`input[name="c_scope_${v}"]:checked`)].map(i=>i.value);if(a.length)scope[v]=a});brief.scope=scope;data.brief=brief;''')

# ---------- monthly questions ----------
i = s.index(" seo:[{k:'content'")
j = s.index("const SUM_Q=[", i)
SPEC = r''' seo:[{k:'content',l:'Content published (titles or links)',type:'long'},{k:'backlinks',l:'New backlinks earned',type:'num'},
  {k:'kwWins',l:'Keyword wins and drops',type:'long',req:1,ph:'e.g. "sofa sets mumbai" 14 → 6'},{k:'tech',l:'Technical SEO fixes',type:'long'},
  {k:'local',l:'Google Business Profile work (posts, reviews, photos)',type:'long'}],
 social:[{k:'posts',l:'Posts published',type:'num',req:1},{k:'reels',l:'Reels / videos published',type:'num'},
  {k:'platforms',l:'Platforms active this month',type:'multi',wide:1,o:['Instagram','Facebook','LinkedIn','YouTube','Pinterest','TikTok']},
  {k:'bestPost',l:'Best performing post and why',type:'long',req:1},{k:'community',l:'Comments, DMs and reviews handled',type:'long'},
  {k:'contentPlan',l:'Content themes planned for next month',type:'long'}],
 gads:[{k:'campaigns',l:'Campaign changes',type:'rows',max:5,wide:1,f:[{k:'name',l:'Campaign'},{k:'type',l:'Type',o:['Search','Shopping','Performance Max','YouTube','Display','Demand Gen','Remarketing']},{k:'action',l:'Change',o:['Launched','Paused','Scaled up','Scaled down','Optimised']},{k:'note',l:'Why / result'}]},
  {k:'bestCamp',l:'Best campaign and why',type:'long',req:1},{k:'worstCamp',l:'Weakest campaign and what we are doing',type:'long'},
  {k:'searchTerms',l:'Keywords added, negatives added, search-term insights',type:'long'},
  {k:'feed',l:'Merchant Center / product feed issues fixed',type:'long'},{k:'budgetChange',l:'Budget changes and reason',type:'long'}],
 meta:[{k:'campaigns',l:'Campaign changes',type:'rows',max:5,wide:1,f:[{k:'name',l:'Campaign'},{k:'type',l:'Objective',o:['Sales','Leads','Traffic','Awareness','Engagement','Retargeting','Advantage+ shopping']},{k:'action',l:'Change',o:['Launched','Paused','Scaled up','Scaled down','Optimised']},{k:'note',l:'Why / result'}]},
  {k:'bestCamp',l:'Best campaign and why',type:'long',req:1},{k:'worstCamp',l:'Weakest campaign and what we are doing',type:'long'},
  {k:'creatives',l:'Creatives tested and the winner',type:'long',req:1},{k:'audiences',l:'Audiences tested',type:'long'},
  {k:'fatigue',l:'Creative fatigue or frequency issues',type:'long'},{k:'budgetChange',l:'Budget changes and reason',type:'long'}]};
'''
s = s[:i] + SPEC + s[j:]

# ---------- entry: compliance on both ad cards ----------
rep("warn=s==='ads'&&(BB.claimsAvoid||BB.regulated==='Yes')", "warn=(s==='gads'||s==='meta')&&(BB.claimsAvoid||BB.regulated==='Yes'||BB.avoid)")

# ---------- report: per-service blocks ----------
i = s.index("  if(s==='seo'){sp.push(bul('Content published'")
j = s.index("  const spH=sp.join('');", i)
s = s[:i] + r'''  if(s==='seo'){sp.push(bul('Content published',R.joinA(A,'content')),blk('Keyword movement',R.joinA(A,'kwWins')),blk('Technical fixes',R.joinA(A,'tech')),blk('Google Business Profile',R.joinA(A,'local')))}
  if(s==='social'){sp.push(blk('Best performing post',R.joinA(A,'bestPost')),blk('Community',R.joinA(A,'community')),blk('Coming up next',R.joinA(A,'contentPlan')))}
  if(s==='gads'){sp.push(blk('Best campaign',R.joinA(A,'bestCamp')),blk('Weakest campaign and our fix',R.joinA(A,'worstCamp')),blk('Keywords and search terms',R.joinA(A,'searchTerms')),blk('Product feed',R.joinA(A,'feed')),blk('Budget changes',R.joinA(A,'budgetChange')))}
  if(s==='meta'){sp.push(blk('Best campaign',R.joinA(A,'bestCamp')),blk('Weakest campaign and our fix',R.joinA(A,'worstCamp')),blk('Creatives tested',R.joinA(A,'creatives')),blk('Audiences tested',R.joinA(A,'audiences')),blk('Budget changes',R.joinA(A,'budgetChange')))}
''' + s[j:]
rep('''  if(s==='seo'){const sum=k=>A.reduce((t,x)=>t+(num(x.a[k])||0),0),p=sum('posts'),bl=sum('backlinks');if(p||bl)h+=`<div class="r-stat">${p?`<div><b>${p}</b>social posts</div>`:''}${bl?`<div><b>${bl}</b>new backlinks</div>`:''}</div>`}''',
'''  {const sum=k=>A.reduce((t,x)=>t+(num(x.a[k])||0),0);if(s==='seo'){const bl=sum('backlinks');if(bl)h+=`<div class="r-stat"><div><b>${bl}</b>new backlinks</div></div>`}
   if(s==='social'){const p=sum('posts'),rl=sum('reels'),pl=[...new Set(A.flatMap(x=>Array.isArray(x.a.platforms)?x.a.platforms:[]))];if(p||rl||pl.length)h+=`<div class="r-stat">${p?`<div><b>${p}</b>posts published</div>`:''}${rl?`<div><b>${rl}</b>reels / videos</div>`:''}${pl.length?`<div><b>${pl.length}</b>${esc(pl.join(', '))}</div>`:''}</div>`}}''')
rep('''  if(s==='ads'){const T=R.allRows(A,'campaigns');if(T.length)h+=`<div class="scroll" style="margin-top:12px"><table class="r-t"><thead><tr><th>Campaign</th><th>Platform</th><th>Change</th><th>Why / result</th></tr></thead><tbody>${T.map(r=>`<tr><td>${esc(r.name||'')}</td><td>${esc(r.platform||'')}</td>''',
'''  if(s==='gads'||s==='meta'){const T=R.allRows(A,'campaigns');if(T.length)h+=`<div class="scroll" style="margin-top:12px"><table class="r-t"><thead><tr><th>Campaign</th><th>${s==='gads'?'Type':'Objective'}</th><th>Change</th><th>Why / result</th></tr></thead><tbody>${T.map(r=>`<tr><td>${esc(r.name||'')}</td><td>${esc(r.type||r.platform||'')}</td>''')
# scope under section heading
rep('''h+=`<div class="r-sec"><h3>${SVC[s]}${hChip(R.latest(A,'health'))}</h3>`;''', '''const scp=((c.brief||{}).scope||{})[s];h+=`<div class="r-sec"><h3>${SVC[s]}${hChip(R.latest(A,'health'))}</h3>${scp&&scp.length?`<div class="r-scope">Scope: ${esc(scp.join(' · '))}</div>`:''}`;''')
rep('.r-health{', '.r-scope{font-size:13px;color:var(--r-mute);margin:-4px 0 10px}\n.r-health{')
# ads overview in report when both platforms
rep('''if(R.needs.length)h+=`<div class="r-need">''', '''if((c.services||[]).includes('gads')&&(c.services||[]).includes('meta')){const ov=['adSpend','adConv','roas','cpa'].map(k=>BY[k]).filter(d=>applies(d,c)&&R.cur[d.k]!=null);if(ov.length)h+=`<div class="r-sec"><h3>Paid ads overview</h3><div class="r-scope">Google Ads and Meta Ads combined</div><div class="scroll"><table class="r-t"><thead><tr><th>Metric</th><th class="n">${esc(R.label)}</th><th class="n">${esc(R.prevLabel)}</th><th class="n">Change</th></tr></thead><tbody>${ov.map(d=>{const x=delta(R.cur[d.k],R.prev[d.k],d);return`<tr><td>${esc(lab(d,c))}</td><td class="n"><b>${fmt(R.cur[d.k],d.u,cc)}</b></td><td class="n">${fmt(R.prev[d.k],d.u,cc)}</td><td class="n"><span class="r-d ${x.c}">${esc(x.t||'—')}</span></td></tr>`}).join('')}</tbody></table></div></div>`}
 if(R.needs.length)h+=`<div class="r-need">''')

# ---------- KPI tiles for ad-only clients ----------
rep("const KPI={ecom:['revenue','conversions','cr','roas','orgSessions','psMobile','aov','adSpend'],lead:['conversions','cr','cpa','sessions','orgSessions','psMobile','adSpend']};",
    "const KPI={ecom:['revenue','conversions','cr','roas','adConv','adSpend','orgSessions','socReach','psMobile','aov'],lead:['conversions','cr','cpa','adConv','adSpend','sessions','orgSessions','socReach','psMobile']};")

open(P, 'w').write(s)
print('patched services')
