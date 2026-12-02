"""One-off patch: questions that adapt to the platform (WordPress, Shopify, PrestaShop, Framer) and business model (e-commerce vs lead generation)."""
import sys, re
P = 'web/index.html'
s = open(P).read()
def rep(a, b, n=1):
    global s
    if a not in s:
        sys.exit('MISSING: ' + a[:110])
    s = s.replace(a, b, n)

# ---------- filter engine: model + platform ----------
rep("const qOn=(q,model)=>!q.only||!model||q.only===model;",
    "const qOn=(q,x)=>{const m=typeof x==='string'?x:x&&x.model,pl=x&&typeof x==='object'?x.platform:null;return(!q.only||!m||q.only===m)&&(!q.plat||!pl||q.plat.includes(pl))};\nconst qOpts=(q,c)=>q.oBy?(q.oBy[c&&c.platform]||q.oBy._):q.o;")
s = re.sub(r"\b(qMissing|reqCount|qMark|qOn)\(([^()]*?),c\.model\)", r"\1(\2,c)", s)
s = re.sub(r"\b(qMissing|qMark)\(([^()]*?),c&&c\.model\)", r"\1(\2,c)", s)
s = s.replace("qMissing(svcQs(s),{...ans,_notes:notes},c.model)", "qMissing(svcQs(s),{...ans,_notes:notes},c)")
s = s.replace("const briefPct=c=>{const all=briefSecs(c).flatMap(x=>x.q),b=c.brief||{},t=reqCount(all,c.model);return t?Math.round((t-qMissing(all,b,c.model).length)/t*100):100};",
              "const briefPct=c=>{const all=briefSecs(c).flatMap(x=>x.q),b=c.brief||{},t=reqCount(all,c);return t?Math.round((t-qMissing(all,b,c).length)/t*100):100};")
s = re.sub(r"function qMark\(pre,list,obj,model\)\{(.*?)qOn\(q,model\)", r"function qMark(pre,list,obj,model){\1qOn(q,model)", s)

# qField: data attrs for live show/hide + platform options
rep("function qField(pre,q,v,dis,c){const id=pre+q.k,", "function qField(pre,q,v,dis,c){const O=qOpts(q,c),id=pre+q.k,")
rep("cls='f'+(q.wide||q.type==='long'&&q.wide?' wide':'')+(q.only?' q-'+q.only:''),D=dis?' disabled':'';",
    "cls='f'+(q.wide||q.type==='long'&&q.wide?' wide':''),D=dis?' disabled':'',DA=(q.only?` data-only=\"${q.only}\"`:'')+(q.plat?` data-plat=\"${q.plat.join('|')}\"`:'');")
s = s.replace('return`<div class="${cls}${q.wide?\' wide\':\'\'}" data-q="${id}">', 'return`<div class="${cls}${q.wide?\' wide\':\'\'}" data-q="${id}"${DA}>')
s = s.replace('return`<div class="${cls}" data-q="${id}">', 'return`<div class="${cls}" data-q="${id}"${DA}>')
s = s.replace('return`<div class="${cls} wide" data-q="${id}">', 'return`<div class="${cls} wide" data-q="${id}"${DA}>')
s = s.replace("${q.o.map(o=>`<option${o===v?' selected':''}>${esc(o)}</option>`).join('')}</select></div>`;", "${O.map(o=>`<option${o===v?' selected':''}>${esc(o)}</option>`).join('')}</select></div>`;")
s = s.replace("<div class=\"seg h3\">${q.o.map(o=>", "<div class=\"seg h3\">${O.map(o=>")
s = s.replace("<div class=\"chips\">${q.o.map(o=>", "<div class=\"chips\">${O.map(o=>")
assert s.count('${DA}') >= 4, s.count('${DA}')

# live sync in the client form (model + platform)
rep("#cform[data-model=ecom] .q-lead,#cform[data-model=lead] .q-ecom{display:none}", "#cform [data-q][hidden]{display:none}")
rep("const qLabel=(q,c)=>c&&c.model==='lead'&&q.l2?q.l2:q.l;", """const qLabel=(q,c)=>c&&c.model==='lead'&&q.l2?q.l2:q.l;
function syncBrief(){const f=$('#cform');if(!f)return;const m=(document.querySelector('input[name=c_model]:checked')||{}).value||'ecom',pl=($('#c_plat')||{}).value||'';f.dataset.model=m;
 f.querySelectorAll('[data-q]').forEach(el=>{const o=el.dataset.only,p=el.dataset.plat;el.hidden=!!((o&&o!==m)||(p&&pl&&!p.split('|').includes(pl)))});
 f.querySelectorAll('.btabs [data-t]').forEach(b=>{const x=BRIEF.find(z=>z.id===b.dataset.t);if(x&&x.t2){const i=b.querySelector('i');b.firstChild.textContent=m==='lead'?x.t2:x.t;if(i)b.appendChild(i)}});
 f.querySelectorAll('[data-pl-only]').forEach(el=>el.hidden=!el.dataset.plOnly.split('|').includes(pl))}""")
rep("else if(t.name==='c_model'){const f=$('#cform');if(f)f.dataset.model=t.value}", "else if(t.name==='c_model'||t.id==='c_plat')syncBrief();")

# call sync after client form renders / draft restore
rep(" if(S.view==='clients'&&S.edit!==null&&$('#cform')){if(!hadForm)restoreDraft('c');", " if(S.view==='clients'&&S.edit!==null&&$('#cform')){if(!hadForm)restoreDraft('c');syncBrief();")
rep("else{Object.keys(d.f||{}).forEach(x=>touched.add(x));const m=document.querySelector('input[name=c_model]:checked');if(m)$('#cform').dataset.model=m.value;", "else{Object.keys(d.f||{}).forEach(x=>touched.add(x));syncBrief();")
# tab titles by model
rep("const tabs=[['basics','Basics & team',null],...BRIEF.map(x=>[x.id,x.t,x])]", "const tabs=[['basics','Basics & team',null],...BRIEF.map(x=>[x.id,c.model==='lead'&&x.t2?x.t2:x.t,x])]")

# ---------- brief questions ----------
WP = "['WordPress']"; SH = "['Shopify']"; PS = "['PrestaShop']"; FR = "['Framer']"
# Products & offers -> lead variants
rep(" {id:'products',t:'Products & offers',hint:'Confirm best-sellers with real sales data, not just what the website shows as \"best selling\".',q:[",
    " {id:'products',t:'Products & offers',t2:'Services & offers',hint:'Confirm the facts with real sales data, not just what the website shows.',q:[")
rep("  {k:'priority',l:'Products or services to prioritise',type:'long',req:1,ph:'One per line'},",
    "  {k:'priority',l:'Products to prioritise',l2:'Services to prioritise',type:'long',req:1,ph:'One per line'},")
rep("  {k:'topSellers',l:'Top 5–10 best sellers (from actual sales data)',type:'long',req:1,ph:'One per line, ideally with monthly units or revenue'},\n  {k:'salesConfirmed',l:'Best-seller list confirmed with the client’s sales data?',type:'select',o:['Yes, confirmed','Not yet: using the website list for now'],req:1},\n  {k:'avoid',l:'Products we should NOT advertise',type:'long',ph:'Low stock, low margin, discontinued… or \"None\"'},\n  {k:'seasonalProducts',l:'Products with seasonal demand',type:'long'},\n  {k:'firstDiscount',l:'First-time customer discount?',type:'select',o:['Yes','No','Planning one']},\n  {k:'offers',l:'Current offers, bundles or free-shipping rules',type:'long'}]},",
"""  {k:'topSellers',l:'Top 5–10 best sellers (from actual sales data)',type:'long',req:1,only:'ecom',ph:'One per line, ideally with monthly units or revenue'},
  {k:'salesConfirmed',l:'Best-seller list confirmed with the client’s sales data?',type:'select',o:['Yes, confirmed','Not yet: using the website list for now'],req:1,only:'ecom'},
  {k:'avoid',l:'Products we should NOT advertise',l2:'Services we should NOT promote',type:'long',ph:'Low stock, low margin, discontinued… or "None"'},
  {k:'seasonalProducts',l:'Products with seasonal demand',l2:'Services with seasonal demand',type:'long'},
  {k:'productCount',l:'Roughly how many products are live?',type:'num',only:'ecom'},
  {k:'aovNow',l:'Typical order value today',type:'money',only:'ecom'},
  {k:'shipping',l:'Shipping zones and free-shipping threshold',type:'text',only:'ecom',ph:'e.g. All NL, free over €50'},
  {k:'payments',l:'Payment methods offered',type:'multi',only:'ecom',o:['Cards','iDEAL','PayPal','Klarna / BNPL','UPI','Cash on delivery','Apple / Google Pay','Bank transfer']},
  {k:'returns',l:'Returns and refund policy (short)',type:'text',only:'ecom'},
  {k:'repeat',l:'Do customers buy again? How often?',type:'text',only:'ecom',ph:'e.g. 30% reorder within 60 days'},
  {k:'firstDiscount',l:'First-time customer discount?',type:'select',o:['Yes','No','Planning one'],only:'ecom'},
  {k:'offers',l:'Current offers, bundles or free-shipping rules',l2:'Current offers (free consultation, audit, discount)',type:'long'},
  {k:'customerValue',l:'Average value of a new customer',type:'money',only:'lead',req:1,ph:'First project or yearly value'},
  {k:'qualified',l:'What makes a lead "qualified" for this client?',type:'long',only:'lead',req:1,ph:'e.g. Business owner, budget over ₹50k, in Mumbai'},
  {k:'closeRate',l:'Roughly how many leads become customers? (%)',type:'num',only:'lead'},
  {k:'salesCycle',l:'How long from first enquiry to sale?',type:'select',only:'lead',o:['Same day','Within a week','2–4 weeks','1–3 months','Longer']},
  {k:'followUp',l:'Who follows up leads, and how fast?',type:'text',only:'lead',req:1,ph:'e.g. Sales team, within 2 hours by phone'}]},""")

PLATFORM = r''' {id:'site',t:'Website & platform',hint:'Questions change with the platform and business model chosen in Basics.',q:[
  {k:'hosting',l:'Hosting provider',type:'text',plat:['WordPress','PrestaShop','Other'],ph:'e.g. Hostinger, SiteGround, Cloudways'},
  {k:'domainAt',l:'Where is the domain registered?',type:'text',ph:'e.g. GoDaddy, Hostinger, Cloudflare'},
  {k:'staging',l:'Is there a staging / test copy of the site?',type:'select',o:YN},
  {k:'adminLevel',l:'Our access level on the site',type:'select',o:['Full admin','Staff / editor account','No access yet'],req:1},
  {k:'wpBuilder',l:'Theme / page builder',type:'select',plat:['WordPress'],req:1,o:['Elementor','Gutenberg (block editor)','Divi','WPBakery','Bricks','Oxygen','Custom theme','Other']},
  {k:'wpWoo',l:'WooCommerce installed?',type:'select',plat:['WordPress'],only:'ecom',o:YN,req:1},
  {k:'wpSeo',l:'SEO plugin',type:'select',plat:['WordPress'],o:['Rank Math','Yoast','All in One SEO','SEOPress','None']},
  {k:'wpCache',l:'Caching / speed plugin',type:'select',plat:['WordPress'],o:['WP Rocket','LiteSpeed Cache','W3 Total Cache','WP Super Cache','Host-level caching','None']},
  {k:'wpForms',l:'Form plugin used for leads',type:'select',plat:['WordPress'],only:'lead',req:1,o:['Contact Form 7','WPForms','Gravity Forms','Elementor Forms','Fluent Forms','Ninja Forms','Other']},
  {k:'wpBackup',l:'How are backups taken?',type:'select',plat:['WordPress'],o:['Host backups','UpdraftPlus','Jetpack / VaultPress','BlogVault','None']},
  {k:'wpSecurity',l:'Security plugin',type:'select',plat:['WordPress'],o:['Wordfence','Sucuri','Solid Security','Host firewall','None']},
  {k:'wpPlugins',l:'Number of active plugins',type:'num',plat:['WordPress'],ph:'High counts often slow the site'},
  {k:'shPlan',l:'Shopify plan',type:'select',plat:['Shopify'],req:1,o:['Basic','Shopify','Advanced','Plus']},
  {k:'shTheme',l:'Theme',type:'text',plat:['Shopify'],req:1,ph:'e.g. Dawn, Impulse, Prestige, custom'},
  {k:'shApps',l:'Number of installed apps',type:'num',plat:['Shopify']},
  {k:'shKeyApps',l:'Key apps in use',type:'multi',plat:['Shopify'],o:['Reviews (Judge.me / Loox / Yotpo)','Email (Klaviyo / Omnisend)','Upsell / cross-sell','Subscriptions','Wishlist','Search & filter','Page builder (GemPages / PageFly)','WhatsApp chat']},
  {k:'shTracking',l:'How is GA4 connected?',type:'select',plat:['Shopify'],o:['Google & YouTube app','Custom pixel / GTM','Theme code (old)','Not connected']},
  {k:'shMarkets',l:'Shopify Markets / multi-currency used?',type:'select',plat:['Shopify'],o:YN},
  {k:'shPayments',l:'Shopify Payments enabled?',type:'select',plat:['Shopify'],o:YN},
  {k:'psVersion',l:'PrestaShop version',type:'select',plat:['PrestaShop'],req:1,o:['1.6','1.7','8.x','9.x','Not sure']},
  {k:'psTheme',l:'Theme',type:'text',plat:['PrestaShop']},
  {k:'psModules',l:'Key modules (analytics, payments, SEO)',type:'long',plat:['PrestaShop']},
  {k:'psTracking',l:'How is GA4 / GTM installed?',type:'select',plat:['PrestaShop'],o:['Module','GTM in theme','Not installed','Not sure']},
  {k:'psMulti',l:'Multi-store or multi-language?',type:'select',plat:['PrestaShop'],o:['No','Multi-language','Multi-store','Both']},
  {k:'frPlan',l:'Framer site plan',type:'select',plat:['Framer'],req:1,o:['Mini','Basic','Pro','Scale','Not sure']},
  {k:'frCms',l:'Is Framer CMS used (blog, case studies)?',type:'select',plat:['Framer'],o:YN},
  {k:'frForms',l:'Where do form submissions go?',type:'select',plat:['Framer'],req:1,o:['Framer forms (email)','Webhook','Zapier / Make','HubSpot','Google Sheets','No forms']},
  {k:'frCode',l:'GTM / GA4 added in Site Settings → Custom code?',type:'select',plat:['Framer'],o:YN,req:1},
  {k:'frLocal',l:'Framer localization (multiple languages)?',type:'select',plat:['Framer'],o:YN},
  {k:'frEcom',l:'How do people buy? (Framer has no built-in checkout)',type:'select',plat:['Framer'],only:'ecom',o:['Shopify Buy Button','Lemon Squeezy / Gumroad','Stripe payment links','Links to another store']},
  {k:'leadChannels',l:'How do leads reach the client?',type:'multi',only:'lead',req:1,o:['Contact form','Phone call','WhatsApp','Booking calendar','Email','Live chat','Lead forms on Meta / Google']},
  {k:'crm',l:'Where are leads stored?',type:'select',only:'lead',req:1,o:['HubSpot','Zoho CRM','Salesforce','Pipedrive','Google Sheets','Email inbox only','Other']},
  {k:'callTrack',l:'Are calls and WhatsApp clicks tracked as conversions?',type:'select',only:'lead',o:['Yes','Clicks only','No']},
  {k:'checkoutFlow',l:'Checkout type',type:'select',only:'ecom',plat:['WordPress','PrestaShop','Other'],o:['One-page checkout','Multi-step checkout','Guest checkout allowed','Account required']},
  {k:'siteNotes',l:'Platform notes (custom code, known issues, developer contacts)',type:'long',wide:1}]},
'''
rep(" {id:'access',t:'Access & tracking',", PLATFORM + " {id:'access',t:'Access & tracking',")

# ---------- monthly questions ----------
rep(" cro:[{k:'pages',l:'Pages or flows we changed',type:'long'},", """ cro:[{k:'pages',l:'Pages or flows we changed',type:'long'},
  {k:'checkout',l:'Product page, cart or checkout changes',type:'long',only:'ecom'},
  {k:'abandon',l:'Why people abandoned checkout (from recordings / surveys)',type:'long',only:'ecom'},
  {k:'forms',l:'Form changes (fields, steps, validation)',type:'long',only:'lead'},
  {k:'leadFeedback',l:'Lead quality feedback from the client',type:'select',only:'lead',req:1,o:['Mostly good','Mixed','Mostly poor','No feedback yet']},
  {k:'landing',l:'Landing pages created or improved',type:'long',only:'lead'},""")
rep(" dev:[{k:'features',l:'Features shipped',type:'long'},{k:'bugs',l:'Bugs fixed',type:'long'},{k:'speedWork',l:'Speed improvements made',type:'long'},\n  {k:'maint',l:'Maintenance done this month',type:'multi',wide:1,req:1,o:['Backup taken','Plugins / apps updated','Security scan','Uptime checked','Forms tested','Checkout tested','Broken links checked']}],",
""" dev:[{k:'features',l:'Features shipped',type:'long'},{k:'bugs',l:'Bugs fixed',type:'long'},{k:'speedWork',l:'Speed improvements made',type:'long'},
  {k:'maint',l:'Maintenance done this month',type:'multi',wide:1,req:1,oBy:{
   WordPress:['Full backup taken','WordPress core updated','Plugins updated','Theme updated','Security scan (malware)','Spam / comments cleaned','Forms tested','Checkout tested','Uptime checked','Broken links checked'],
   Shopify:['Apps reviewed (unused removed)','Theme updated','Checkout tested','Product feed checked','Broken links checked','Speed checked','Uptime checked'],
   PrestaShop:['Full backup taken','Modules updated','Security patches applied','Cache cleared','Checkout tested','Payment modules tested','Broken links checked'],
   Framer:['Site published and checked on mobile','Forms tested','CMS items reviewed','Redirects checked','Custom code / tracking checked','Broken links checked'],
   _:['Backup taken','Plugins / apps updated','Security scan','Uptime checked','Forms tested','Checkout tested','Broken links checked']}},
  {k:'wpChanges',l:'Plugins added or removed, and why',type:'long',plat:['WordPress']},
  {k:'wpPhp',l:'PHP version now',type:'text',plat:['WordPress'],ph:'e.g. 8.2'},
  {k:'shAppsChange',l:'Shopify apps added or removed, and why',type:'long',plat:['Shopify']},
  {k:'shAdmin',l:'Store settings changed (shipping, payments, markets, taxes)',type:'long',plat:['Shopify']},
  {k:'psModChange',l:'Modules added, updated or removed',type:'long',plat:['PrestaShop']},
  {k:'frPublish',l:'Pages, CMS items or components published',type:'long',plat:['Framer']}],""")
rep(" seo:[{k:'content',l:'Content published (titles or links)',type:'long'},", """ seo:[{k:'content',l:'Content published (titles or links)',type:'long'},
  {k:'pagesOpt',l:'Product / collection pages optimised',l2:'Service / location pages optimised',type:'long'},
  {k:'schema',l:'Structured data added or fixed',type:'select',o:['Product / offer schema','Review schema','FAQ schema','Local business schema','Article schema','None this month']},""")
rep("  {k:'feed',l:'Merchant Center / product feed issues fixed',type:'long'},", "  {k:'feed',l:'Merchant Center / product feed issues fixed',type:'long',only:'ecom'},\n  {k:'leadQ',l:'Lead quality from Google Ads (spam, qualified share)',type:'long',only:'lead'},")
rep("  {k:'fatigue',l:'Creative fatigue or frequency issues',type:'long'},", "  {k:'fatigue',l:'Creative fatigue or frequency issues',type:'long'},\n  {k:'catalogAds',l:'Catalog / Advantage+ shopping performance',type:'long',only:'ecom'},\n  {k:'leadForms',l:'Instant lead forms vs website leads: quality',type:'long',only:'lead'},")
rep(" {k:'meeting',l:'Next review meeting',type:'text',ph:'e.g. 10 Dec, 4 pm call'}];", """ {k:'meeting',l:'Next review meeting',type:'text',ph:'e.g. 10 Dec, 4 pm call'},
 {k:'leadQuality',l:'Client\\u2019s feedback on lead quality this month',type:'select',only:'lead',req:1,o:['Mostly good','Mixed','Mostly poor','No feedback yet']},
 {k:'stockIssues',l:'Stock, pricing or delivery issues that affected sales',type:'long',only:'ecom'}];""")

# monthly forms: render only questions that apply to this client
rep("<div class=\"qgrid\">${svcQs(s).map(q=>qField('q_'+s+'_',q,'',!ed,c)).join('')}</div>", "<div class=\"qgrid\">${svcQs(s).filter(q=>qOn(q,c)).map(q=>qField('q_'+s+'_',q,'',!ed,c)).join('')}</div>")
rep("${SUM_Q.map(q=>qField('q_sum_',q,'',!es,c)).join('')}", "${SUM_Q.filter(q=>qOn(q,c)).map(q=>qField('q_sum_',q,'',!es,c)).join('')}")
# summary required checks should respect the client
s = s.replace("qMissing(SUM_Q,{...sa,_hl:hl,_next:nx})", "qMissing(SUM_Q,{...sa,_hl:hl,_next:nx},c)")
s = s.replace("const ms=$('#m_sum');if(ms){const o=qRead('q_sum_',SUM_Q),t=reqCount(SUM_Q);ms.innerHTML=meter(t-qMissing(SUM_Q,o).length,t,'required answered')}",
              "const ms=$('#m_sum');if(ms){const o=qRead('q_sum_',SUM_Q),t=reqCount(SUM_Q,c);ms.innerHTML=meter(t-qMissing(SUM_Q,o,c).length,t,'required answered')}")
s = s.replace("const c=curClient(),o=qRead('q_sum_',SUM_Q),miss=qMissing(SUM_Q,o);qMark('q_sum_',SUM_Q,o);", "const c=curClient(),o=qRead('q_sum_',SUM_Q),miss=qMissing(SUM_Q,o,c);qMark('q_sum_',SUM_Q,o,c);")

# ---------- metrics by model ----------
rep(" {k:'formRate',l:'Form completion rate',s:'cro',u:'p',a:'avg',b:1,only:'lead',g:'Funnel'},", """ {k:'formRate',l:'Form completion rate',s:'cro',u:'p',a:'avg',b:1,only:'lead',g:'Funnel'},
 {k:'calls',l:'Phone / WhatsApp enquiries',s:'cro',u:'n',a:'sum',b:1,only:'lead',g:'Lead quality'},
 {k:'qualLeads',l:'Qualified leads (client confirmed)',s:'cro',u:'n',a:'sum',b:1,only:'lead',g:'Lead quality'},
 {k:'wonLeads',l:'Leads that became customers',s:'cro',u:'n',a:'sum',b:1,only:'lead',g:'Lead quality'},
 {k:'returning',l:'Returning customer rate',s:'cro',u:'p',a:'avg',b:1,only:'ecom',g:'Funnel'},
 {k:'refunds',l:'Refunds / returns',s:'cro',u:'n',a:'sum',b:-1,only:'ecom',g:'Funnel'},""")
rep(" {k:'aov',l:'Average order value',s:'cro',u:'m',b:1,only:'ecom',c:o=>div(o.revenue,o.conversions),after:'revenue'},",
    " {k:'aov',l:'Average order value',s:'cro',u:'m',b:1,only:'ecom',c:o=>div(o.revenue,o.conversions),after:'revenue'},\n {k:'qualRate',l:'Qualified lead rate',s:'cro',u:'p',b:1,only:'lead',c:o=>div(o.qualLeads,o.conversions)*100||null,after:'wonLeads'},\n {k:'closeRate',l:'Lead-to-customer rate',s:'cro',u:'p',b:1,only:'lead',c:o=>div(o.wonLeads,o.conversions)*100||null,after:'wonLeads'},\n {k:'cpql',l:'Ad cost per qualified lead',s:'ads',u:'m',b:-1,only:'lead',c:o=>div(sum(o.gSpend,o.mSpend),o.qualLeads)},")
rep("lead:['conversions','cr','cpa','adConv','adSpend','sessions','orgSessions','socReach','psMobile']", "lead:['conversions','qualLeads','cr','cpa','cpql','adSpend','sessions','orgSessions','socReach','psMobile']")

# ---------- report: show new detail ----------
rep("  if(s==='cro'){sp.push(blk('Pages and flows changed',R.joinA(A,'pages')),blk('What visitor recordings showed',R.joinA(A,'insights')))}",
    "  if(s==='cro'){sp.push(blk('Pages and flows changed',R.joinA(A,'pages')),blk('Product, cart and checkout',R.joinA(A,'checkout')),blk('Why people left checkout',R.joinA(A,'abandon')),blk('Form changes',R.joinA(A,'forms')),blk('Landing pages',R.joinA(A,'landing')),blk('Lead quality (your feedback)',R.latest(A,'leadFeedback')),blk('What visitor recordings showed',R.joinA(A,'insights')))}")
rep("  if(s==='dev'){sp.push(bul('Features shipped',R.joinA(A,'features')),bul('Bugs fixed',R.joinA(A,'bugs')),blk('Speed improvements',R.joinA(A,'speedWork')))}",
    "  if(s==='dev'){sp.push(bul('Features shipped',R.joinA(A,'features')),bul('Bugs fixed',R.joinA(A,'bugs')),blk('Speed improvements',R.joinA(A,'speedWork')),blk('Plugins changed',R.joinA(A,'wpChanges')),blk('Apps changed',R.joinA(A,'shAppsChange')),blk('Store settings changed',R.joinA(A,'shAdmin')),blk('Modules changed',R.joinA(A,'psModChange')),blk('Published in Framer',R.joinA(A,'frPublish')))}")
rep("blk('Google Business Profile',R.joinA(A,'local')))}", "blk('Google Business Profile',R.joinA(A,'local')),blk(c.model==='lead'?'Service and location pages':'Product and collection pages',R.joinA(A,'pagesOpt')))}")
rep("blk('Product feed',R.joinA(A,'feed')),", "blk('Product feed',R.joinA(A,'feed')),blk('Lead quality',R.joinA(A,'leadQ')),")
rep("blk('Audiences tested',R.joinA(A,'audiences')),", "blk('Audiences tested',R.joinA(A,'audiences')),blk('Catalog / Advantage+ shopping',R.joinA(A,'catalogAds')),blk('Lead forms vs website leads',R.joinA(A,'leadForms')),")
rep("if(R.risks||R.meeting)h+=`<div class=\"r-grid2\">${blk('Risks we are watching',R.risks)}${blk('Next review meeting',R.meeting)}</div>`;",
    "{const lq=R.latest(R.sumA,'leadQuality'),st=R.latest(R.sumA,'stockIssues');if(R.risks||R.meeting||lq||st)h+=`<div class=\"r-grid2\">${blk('Risks we are watching',R.risks)}${blk('Stock, pricing and delivery',st)}${blk('Lead quality this month',lq)}${blk('Next review meeting',R.meeting)}</div>`}")

# client form: platform hint under platform select
rep('<div class="f"><label for="c_plat">Platform</label>', '<div class="f"><label for="c_plat">Platform</label>')

open(P, 'w').write(s)
print('patched platform + model questions')
