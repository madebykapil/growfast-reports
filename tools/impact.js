/* ---------- changes & impact: every task scored benefit-first, measured before vs after ---------- */
const CST=[['idea','Idea'],['planned','Planned'],['doing','In progress'],['live','Live'],['measured','Measured'],['dropped','Dropped']],CSTL=Object.fromEntries(CST);
const ICEL={i:['Tiny','Small','Medium','Big','Huge'],c:['Guess','Hunch','Some data','Good data','Proven'],e:['Hours','A day','A few days','A week','Weeks']};
const ice=x=>(+x.impact||3)*(+x.confidence||3)*(6-(+x.effort||3));
const prio=x=>{const s=ice(x);return s>=60?['High','hi',s]:s>=27?['Medium','md',s]:['Low','lo',s]};
const kv=(c,k,m)=>{if(!c||!m)return null;const v=aggregate([monthData(c.id,m)])[k];return v==null||!isFinite(v)?null:v};
function impactOf(x,c){const d=BY[x.kpi];const lm=x.live_date?String(x.live_date).slice(0,7):null,bm=lm?addM(lm,-1):null,am=lm?addM(lm,1):null;
 const aB=d?kv(c,x.kpi,bm):null,aR=d&&am&&am<=NOW?kv(c,x.kpi,am):null;
 const base=x.baseline!=null&&x.baseline!==''?+x.baseline:aB,res=x.result!=null&&x.result!==''?+x.result:aR;
 let up=null;if(base!=null&&res!=null&&base!==0)up=(res-base)/Math.abs(base)*100;
 const good=up==null||!d||!d.b?null:(d.b<0?up<0:up>0);
 return{d,lm,bm,am,aB,aR,base,res,up,good}}
const upTxt=(I)=>I.up==null?'':(I.up>0?'+':'')+(Math.abs(I.up)>=100?Math.round(I.up):I.up.toFixed(1))+'%';
const canCh=(c,s)=>!!c&&(isAdmin||(!c.archived&&(c.manager===me||(c.assign||{})[s]===me)));
const chSvcs=c=>(c&&c.services||[]).filter(s=>SVC[s]&&canCh(c,s));
const kpiList=(c,s)=>ALL.filter(d=>applies(d,c)&&(d.s===s||(d.s==='ads'&&(s==='gads'||s==='meta'))||(d.s==='cro'&&['dev','seo','social'].includes(s)&&['sessions','conversions','revenue','cr','aov','engage'].includes(d.k))));
const DEFK={cro:'cr',dev:'psMobile',seo:'orgSessions',social:'socReach',gads:'gConv',meta:'mConv'};
function kpiOptions(c,s,cur){const L=kpiList(c,s);const groups={};L.forEach(d=>{const g=d.s===s?SVC[s]:d.s==='ads'?'All paid ads':'Whole website';(groups[g]=groups[g]||[]).push(d)});
 if(!cur||!L.some(d=>d.k===cur))cur=(L.find(d=>d.k===DEFK[s])||L[0]||{}).k;
 return Object.entries(groups).map(([g,ds])=>`<optgroup label="${esc(g)}">${ds.map(d=>`<option value="${d.k}"${d.k===cur?' selected':''}>${esc(lab(d,c))}</option>`).join('')}</optgroup>`).join('')}
const seg5=(n,k,v)=>`<div class="seg ice" role="radiogroup" aria-label="${esc(n)}">${[1,2,3,4,5].map(i=>`<label title="${esc(ICEL[k][i-1])}"><input type="radio" name="ch_${k}" value="${i}"${+v===i?' checked':''}><b>${i}</b><small>${esc(ICEL[k][i-1])}</small></label>`).join('')}</div>`;
function chForm(c,x){const sv=chSvcs(c);if(!sv.length)return'';const s=x.service&&sv.includes(x.service)?x.service:sv[0],ppl=Object.entries(members).filter(([,p])=>p.active!==false).sort((a,b)=>a[1].name.localeCompare(b[1].name));
 const I=x.id?impactOf(x,c):impactOf({...x,service:s},c),d=BY[x.kpi]||BY[DEFK[s]],u=d?d.u:'n';
 return `<div class="panel chform" id="chform"><h3 style="margin:0 0 4px">${x.id?'Edit change':'Add a change'}</h3><p class="muted" style="margin:0 0 14px">One task or change, the number it should move, and how sure we are. The list ranks everything by benefit, so the team always works on what helps ${esc(c.name)} most.</p>
 <div class="grid"><div class="f wide"><label for="ch_title">What are we changing? <span class="req">*</span></label><input id="ch_title" maxlength="160" value="${esc(x.title||'')}" placeholder="e.g. Sticky add-to-cart button on mobile product pages"></div>
 <div class="f"><label for="ch_svc">Area</label><select id="ch_svc">${sv.map(k=>`<option value="${k}"${k===s?' selected':''}>${esc(SVC[k])}</option>`).join('')}</select></div>
 <div class="f"><label for="ch_kpi">Number it should move <span class="req">*</span></label><select id="ch_kpi">${kpiOptions(c,s,x.kpi)}</select></div>
 <div class="f"><label for="ch_status">Status</label><select id="ch_status">${CST.map(([k,l])=>`<option value="${k}"${(x.status||'idea')===k?' selected':''}>${l}</option>`).join('')}</select></div>
 <div class="f"><label for="ch_owner">Who does it</label><select id="ch_owner"><option value="">Not assigned</option>${ppl.map(([id,p])=>`<option value="${esc(id)}"${x.owner===id?' selected':''}>${esc(p.name)}</option>`).join('')}</select></div>
 <div class="f wide"><label for="ch_exp">Expected benefit</label><textarea id="ch_exp" rows="2" maxlength="600" placeholder="What should improve, by roughly how much, and why? e.g. Mobile visitors can add to cart without scrolling: +10% add-to-cart rate">${esc(x.expected||'')}</textarea></div>
 <div class="f wide"><label>Benefit score</label><div class="icewrap"><div><span class="icel">Impact if it works</span>${seg5('Impact','i',x.impact||3)}</div><div><span class="icel">How sure are we</span>${seg5('Confidence','c',x.confidence||3)}</div><div><span class="icel">Effort</span>${seg5('Effort','e',x.effort||3)}</div></div><div id="ch_prio" class="muted" style="margin-top:6px"></div></div>
 <div class="f"><label for="ch_live">Went live on</label><input type="date" id="ch_live" value="${esc(x.live_date||'')}" max="${TODAY}"></div>
 <div class="f"><label for="ch_base">Before</label><input id="ch_base" inputmode="decimal" value="${x.baseline??''}" placeholder="${I.aB!=null?'Auto: '+esc(fmt(I.aB,u,c.currency))+' ('+esc(mLab(I.bm))+')':'Month before it went live'}"></div>
 <div class="f"><label for="ch_res">After</label><input id="ch_res" inputmode="decimal" value="${x.result??''}" placeholder="${I.aR!=null?'Auto: '+esc(fmt(I.aR,u,c.currency))+' ('+esc(mLab(I.am))+')':'First full month after'}"></div>
 <div class="f wide"><label for="ch_notes">Notes</label><textarea id="ch_notes" rows="2" maxlength="1000" placeholder="Links, test setup, anything worth remembering">${esc(x.notes||'')}</textarea></div></div>
 <p class="muted" style="font-size:12px;margin:6px 0 0">Before and After fill in by themselves from the monthly numbers: the month before it went live, and the first full month after. Type a number only to override.</p>
 <div class="row" style="margin-top:14px;gap:8px"><button class="btn pri" data-a="chSave" data-id="${esc(x.id||'')}">${x.id?'Save change':'Add change'}</button><button class="btn" data-a="chCancel">Cancel</button>${x.id&&(isAdmin||x.created_by===me)?(S.confirm==='chdel'+x.id?`<button class="btn danger" data-a="chDel" data-id="${esc(x.id)}">Click again to delete</button>`:`<button class="btn danger" data-a="chDelAsk" data-id="${esc(x.id)}">Delete</button>`):''}</div></div>`}
function chPrioLine(){const g=n=>+((document.querySelector(`input[name=ch_${n}]:checked`)||{}).value||3);const el=$('#ch_prio');if(!el)return;const x={impact:g('i'),confidence:g('c'),effort:g('e')},[l,cl,s]=prio(x);el.innerHTML=`<span class="prio ${cl}">${l} benefit · ${s}</span> Impact × confidence × ease (6 − effort), out of 125.`}
function chRow(x,c){const[pl,pc,ps]=prio(x),I=impactOf(x,c),d=I.d,u=d?d.u:'n',own=x.owner&&members[x.owner]?members[x.owner].name:'';
 const res=I.base!=null||I.res!=null?`<div class="chnum"><span>${I.base!=null?esc(fmt(I.base,u,c.currency)):'—'}</span><span class="arr">→</span><span>${I.res!=null?esc(fmt(I.res,u,c.currency)):'…'}</span>${I.up!=null?`<b class="upc ${I.good===true?'good':I.good===false?'bad':''}">${esc(upTxt(I))}</b>`:''}</div>`:(['live','measured'].includes(x.status)?'<div class="chnum muted">Waiting for the month after to finish</div>':'');
 return `<div class="chrow st-${x.status}"><div class="chp"><span class="prio ${pc}" title="Benefit score ${ps} of 125">${pl}<small>${ps}</small></span></div>
 <div class="chm"><b>${esc(x.title)}</b><div class="muted chmeta"><span class="sdot ${esc(x.service)}"></span>${esc(SVC[x.service]||'')} · ${d?esc(lab(d,c)):esc(x.kpi)}${own?' · '+esc(own):''}${x.live_date?' · live '+esc(new Date(x.live_date+'T00:00').toLocaleDateString(undefined,{day:'numeric',month:'short',year:'numeric'})):''}</div>${x.expected?`<div class="chexp">${esc(x.expected)}</div>`:''}</div>
 <div class="chr"><span class="chip cst ${esc(x.status)}">${esc(CSTL[x.status]||x.status)}</span>${res}${canCh(c,x.service)?`<button class="btn sm" data-a="chEdit" data-id="${esc(x.id)}">Edit</button>`:''}</div></div>`}
function viewImpact(){const c=curClient();
 if(!c)return `<div class="panel empty">${typeof blob!=='undefined'?blob:''}<h2>No project selected</h2><p>Pick a project to see its changes and what they did.</p><button class="btn acc" data-a="go" data-v="clients">Go to projects</button></div>`;
 const L=changes.filter(x=>x.client_id===c.id),tab=S.chTab||'todo',can=chSvcs(c).length>0;
 const todo=L.filter(x=>['idea','planned','doing'].includes(x.status)).sort((a,b)=>ice(b)-ice(a)||String(a.created_at).localeCompare(String(b.created_at)));
 const done=L.filter(x=>['live','measured'].includes(x.status)).sort((a,b)=>String(b.live_date||'').localeCompare(String(a.live_date||'')));
 const drop=L.filter(x=>x.status==='dropped');
 const meas=done.map(x=>impactOf(x,c)).filter(I=>I.up!=null),wins=meas.filter(I=>I.good===true).length,best=meas.filter(I=>I.good===true).sort((a,b)=>Math.abs(b.up)-Math.abs(a.up))[0];
 let h=`<div class="panel"><div class="row" style="justify-content:space-between;align-items:flex-start;gap:12px"><div><h2 style="margin:0">Changes & impact · ${esc(c.name)}</h2><p class="muted" style="margin:4px 0 0">Every task ranked by benefit. Once it goes live, we see how much it moved the number.</p></div>${can&&S.chEdit==null?'<button class="btn acc" data-a="chNew">+ Add change</button>':''}</div>`;
 h+=`<div class="chstats"><div><b>${todo.length}</b><span>to do, best first</span></div><div><b>${done.length}</b><span>shipped</span></div><div><b>${meas.length?wins+' of '+meas.length:'—'}</b><span>measured wins</span></div><div><b>${best?esc(upTxt(best)):'—'}</b><span>${best?'best: '+esc(lab(best.d,c)):'best result'}</span></div></div>`;
 if(S.chEdit!=null){const x=S.chEdit==='new'?{}:L.find(y=>y.id===S.chEdit)||{};h+=chForm(c,x)}
 h+=`<div class="seg chtabs" role="tablist"><label><input type="radio" name="chtab" value="todo"${tab==='todo'?' checked':''}>To do (${todo.length})</label><label><input type="radio" name="chtab" value="done"${tab==='done'?' checked':''}>Shipped & results (${done.length})</label>${drop.length?`<label><input type="radio" name="chtab" value="drop"${tab==='drop'?' checked':''}>Dropped (${drop.length})</label>`:''}</div>`;
 const list=tab==='done'?done:tab==='drop'?drop:todo;
 h+=list.length?`<div class="chlist">${list.map(x=>chRow(x,c)).join('')}</div>`:`<div class="empty" style="padding:28px 10px"><p>${tab==='done'?'Nothing shipped yet. Set a change to Live with the date it went live, and its result shows here.':can?'No ideas yet. Add the first change, and give it a benefit score so the best ideas rise to the top.':'No changes yet.'}</p>${can&&tab==='todo'&&S.chEdit==null?'<button class="btn acc" data-a="chNew">+ Add change</button>':''}</div>`;
 return h+'</div>'}
function chRead(c){const v=id=>($('#'+id)||{}).value||'',g=n=>+((document.querySelector(`input[name=ch_${n}]:checked`)||{}).value||3),numv=id=>{const t=v(id).trim().replace(/[^\d.,-]/g,'').replace(',','.');return t===''?null:(isFinite(+t)?+t:NaN)};
 return{client_id:c.id,title:v('ch_title').trim(),service:v('ch_svc'),kpi:v('ch_kpi'),status:v('ch_status')||'idea',owner:v('ch_owner')||null,expected:v('ch_exp').trim(),impact:g('i'),confidence:g('c'),effort:g('e'),live_date:v('ch_live')||null,baseline:numv('ch_base'),result:numv('ch_res'),notes:v('ch_notes').trim()}}
function reportChanges(R){const c=R.c,L=changes.filter(x=>x.client_id===c.id);if(!L.length)return'';
 const inP=m=>m&&R.months.includes(m);
 const shipped=L.filter(x=>['live','measured'].includes(x.status)).map(x=>({x,I:impactOf(x,c)})).filter(o=>inP(o.I.lm)||inP(o.I.am)).sort((a,b)=>String(a.x.live_date).localeCompare(String(b.x.live_date)));
 const next=L.filter(x=>['planned','doing'].includes(x.status)).sort((a,b)=>ice(b)-ice(a)).slice(0,5);
 if(!shipped.length&&!next.length)return'';let h=`<div class="r-sec"><h3>What we changed and what it did</h3>`;
 if(shipped.length)h+=`<div class="scroll"><table class="r-t"><thead><tr><th>Change</th><th>Measured on</th><th class="n">Before</th><th class="n">After</th><th class="n">Impact</th></tr></thead><tbody>${shipped.map(({x,I})=>{const u=I.d?I.d.u:'n';return`<tr><td><b>${esc(x.title)}</b><div class="r-sub">${esc(SVC[x.service]||'')}${x.live_date?' · live '+esc(mLab(I.lm)):''}</div></td><td>${I.d?esc(lab(I.d,c)):''}</td><td class="n">${I.base!=null?esc(fmt(I.base,u,c.currency)):'—'}</td><td class="n">${I.res!=null?esc(fmt(I.res,u,c.currency)):'measuring'}</td><td class="n"><span class="r-d ${I.good===true?'good':I.good===false?'bad':'flat'}">${I.up!=null?esc(upTxt(I)):'—'}</span></td></tr>`}).join('')}</tbody></table></div>`;
 if(next.length)h+=`<div class="r-blk" style="margin-top:12px"><b class="t">Coming next, highest benefit first</b><ul class="r-list">${next.map(x=>`<li>${esc(x.title)}${BY[x.kpi]?` <span class="r-sub">(to improve ${esc(lab(BY[x.kpi],c).toLowerCase())})</span>`:''}</li>`).join('')}</ul></div>`;
 return h+`<div class="r-scope" style="margin-top:8px">Before is the month before a change went live; after is the first full month after. Other things change too, so read these as a strong signal, not a lab result.</div></div>`}
