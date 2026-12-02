"""One-off patch: shows brief targets, baseline, health, client needs and service details in reports."""
import sys
P = 'web/index.html'
s = open(P).read()
def rep(a, b):
    global s
    if a not in s:
        sys.exit('MISSING: ' + a[:100])
    s = s.replace(a, b, 1)

# ---- buildReport: collect answers ----
rep('''const lastE=[...months].reverse().map(m=>ent(c.id,m)).find(e=>e&&e.next);''','''const lastE=[...months].reverse().map(m=>ent(c.id,m)).find(e=>e&&e.next);
 const ans={};SK.forEach(s=>{ans[s]=months.map(m=>({m,a:(sdoc(c.id,m,s)||{}).answers||{}}))});
 const sumA=months.map(m=>({m,a:(ent(c.id,m)||{}).answers||{}}));
 const latest=(arr,k)=>{for(let i=arr.length-1;i>=0;i--){const v=arr[i].a[k];if(filled(v))return v}return''};
 const joinA=(arr,k)=>arr.map(x=>{const v=x.a[k];return filled(v)?(Q?mLab(x.m)+':\\n':'')+v:''}).filter(Boolean).join('\\n\\n');
 const allRows=(arr,k)=>arr.flatMap(x=>Array.isArray(x.a[k])?x.a[k]:[]);
 const needs=[];SK.forEach(s=>{if((c.services||[]).includes(s))lines(latest(ans[s],'clientNeeds')).forEach(l=>{if(!/^(nothing|none|n\\/a|-)\\.?$/i.test(l))needs.push(l)})});lines(latest(sumA,'clientReq')).forEach(l=>{if(!/^(nothing|none|n\\/a|-)\\.?$/i.test(l)&&!needs.includes(l))needs.push(l)});''')
rep('''has:list.length>0,missing:months.filter(m=>!monthData(c.id,m))}}''','''has:list.length>0,missing:months.filter(m=>!monthData(c.id,m)),ans,sumA,latest,joinA,allRows,needs,overall:latest(sumA,'overall'),risks:latest(sumA,'risks'),meeting:latest(sumA,'meeting')}}
const TGT={revenue:['t_rev',1],conversions:['t_conv',1],cr:['t_cr',0],roas:['t_roas',0],cpa:['t_cpa',0],orgSessions:['t_org',1]};
const BSL={sessions:'b_sessions',conversions:'b_conv',revenue:'b_rev',cr:'b_cr',psMobile:'b_ps',orgSessions:'b_org',roas:'b_roas',cpa:'b_cpa'};
const hChip=h=>h?`<span class="r-health ${HCLS[h]||''}">${esc(h)}</span>`:'';
const linkList=t=>lines(t).filter(l=>/^https:\\/\\//i.test(l)).map(l=>`<li><a href="${esc(l)}" target="_blank" rel="noopener">${esc(l.replace(/^https:\\/\\//,'').slice(0,70))}</a></li>`).join('');
const blk=(t,v)=>filled(v)?`<div class="r-blk"><b class="t">${t}</b><p>${esc(v)}</p></div>`:'';
const bul=(t,v)=>{const L=lines(v);return L.length?`<div class="r-blk"><b class="t">${t}</b><ul class="r-list">${L.map(x=>`<li>${esc(x)}</li>`).join('')}</ul></div>`:''};''')

# ---- header: overall health ----
rep('''<div class="r-cl">${esc(c.name)}</div></div><div class="r-pd">''','''<div class="r-cl">${esc(c.name)}${hChip(R.overall)}</div></div><div class="r-pd">''')

# ---- KPI tiles: target + since start ----
rep('''return`<div class="r-k"><div class="r-kl">${esc(lab(d,c))}</div><div class="r-kv">${fmt(R.cur[d.k],d.u,cc)}</div><div class="r-d ${x.c}">${x.t?esc(x.t)+' vs '+esc(R.prevLabel):'&nbsp;'}</div></div>`}).join('')}</div>`;''',
'''const b=c.brief||{},n=R.months.length,v=R.cur[d.k];let extra='';
  const tg=TGT[d.k];if(tg&&filled(b[tg[0]])){const tv=num(b[tg[0]])*(tg[1]?n:1);if(tv){const pct=d.b<0?(v<=tv?100:Math.max(0,tv/v*100)):Math.min(100,v/tv*100);extra+=`<div class="r-tgt">Target <b>${fmt(tv,d.u,cc)}</b> · ${d.b<0?(v<=tv?'on target':'above target'):Math.round(v/tv*100)+'% there'}</div><div class="r-meter"><i style="width:${pct.toFixed(0)}%"></i></div>`}}
  const bk=BSL[d.k];if(bk&&filled(b[bk])){const bv=num(b[bk]),per=tg&&tg[1]||['sessions','conversions','revenue','orgSessions'].includes(d.k)?v/n:v,y=delta(per,bv,d);if(y.t)extra+=`<div class="r-tgt"><span class="r-d ${y.c}">${esc(y.t)}</span> since we started${b.b_month?' ('+esc(mLab(b.b_month))+')':''}</div>`}
  return`<div class="r-k"><div class="r-kl">${esc(lab(d,c))}</div><div class="r-kv">${fmt(v,d.u,cc)}</div><div class="r-d ${x.c}">${x.t?esc(x.t)+' vs '+esc(R.prevLabel):'&nbsp;'}</div>${extra}</div>`}).join('')}</div>`;''')

# ---- needs + risks after highlights ----
rep('''${R.next?`<div class="r-box"><h4>Plan for ${R.Q?'next quarter':'next month'}</h4><p>${esc(R.next)}</p></div>`:''}</div>`;''','''${R.next?`<div class="r-box"><h4>Plan for ${R.Q?'next quarter':'next month'}</h4><p>${esc(R.next)}</p></div>`:''}</div>`;
 if(R.needs.length)h+=`<div class="r-need"><h4>What we need from you</h4><ul>${R.needs.map(x=>`<li>${esc(x)}</li>`).join('')}</ul></div>`;
 if(R.risks||R.meeting)h+=`<div class="r-grid2">${blk('Risks we are watching',R.risks)}${blk('Next review meeting',R.meeting)}</div>`;''')

# ---- per service details ----
rep('''for(const s of c.services||[]){if(!SVC[s])continue;const rows=ALL.filter(d=>d.s===s&&applies(d,c)&&(R.cur[d.k]!=null||R.prev[d.k]!=null));if(!rows.length&&!R.notes[s])continue;
  h+=`<div class="r-sec"><h3>${SVC[s]}</h3>`;''','''for(const s of c.services||[]){if(!SVC[s])continue;const rows=ALL.filter(d=>d.s===s&&applies(d,c)&&(R.cur[d.k]!=null||R.prev[d.k]!=null)),A=R.ans[s],hasA=A.some(x=>Object.keys(x.a).length);if(!rows.length&&!R.notes[s]&&!hasA)continue;
  h+=`<div class="r-sec"><h3>${SVC[s]}${hChip(R.latest(A,'health'))}</h3>`;''')
rep('''if(R.notes[s])h+=`<div class="r-notes"><b>What we did</b><p>${esc(R.notes[s])}</p></div>`;h+=`</div>`}''','''h+=`<div class="r-grid2">${R.Q?blk('What we completed',R.notes[s]):bul('What we completed',R.notes[s])}${blk('Results',R.joinA(A,'impact'))}</div>`;
  const sp=[];
  if(s==='cro'){sp.push(blk('Pages and flows changed',R.joinA(A,'pages')),blk('What visitor recordings showed',R.joinA(A,'insights')))}
  if(s==='dev'){sp.push(bul('Features shipped',R.joinA(A,'features')),bul('Bugs fixed',R.joinA(A,'bugs')),blk('Speed improvements',R.joinA(A,'speedWork')))}
  if(s==='seo'){sp.push(bul('Content published',R.joinA(A,'content')),blk('Keyword movement',R.joinA(A,'kwWins')),blk('Technical fixes',R.joinA(A,'tech')),blk('Best performing post',R.joinA(A,'bestPost')))}
  if(s==='ads'){sp.push(blk('Best campaign',R.joinA(A,'bestCamp')),blk('Weakest campaign and our fix',R.joinA(A,'worstCamp')),blk('Creatives and audiences tested',R.joinA(A,'creatives')),blk('Budget changes',R.joinA(A,'budgetChange')))}
  const spH=sp.join('');if(spH)h+=`<div class="r-grid2">${spH}</div>`;
  if(s==='seo'){const sum=k=>A.reduce((t,x)=>t+(num(x.a[k])||0),0),p=sum('posts'),bl=sum('backlinks');if(p||bl)h+=`<div class="r-stat">${p?`<div><b>${p}</b>social posts</div>`:''}${bl?`<div><b>${bl}</b>new backlinks</div>`:''}</div>`}
  if(s==='dev'){const mt=[...new Set(A.flatMap(x=>Array.isArray(x.a.maint)?x.a.maint:[]))];if(mt.length)h+=`<div class="r-blk" style="margin-top:12px"><b class="t">Maintenance done</b><div class="r-ticks">${mt.map(x=>`<span>✓ ${esc(x)}</span>`).join('')}</div></div>`}
  if(s==='cro'){const T=R.allRows(A,'tests');if(T.length)h+=`<div class="scroll" style="margin-top:12px"><table class="r-t"><thead><tr><th>A/B test</th><th>Result</th><th>Status</th></tr></thead><tbody>${T.map(r=>`<tr><td>${esc(r.name||'')}</td><td>${esc(r.result||'')}</td><td>${esc(r.status||'')}</td></tr>`).join('')}</tbody></table></div>`}
  if(s==='ads'){const T=R.allRows(A,'campaigns');if(T.length)h+=`<div class="scroll" style="margin-top:12px"><table class="r-t"><thead><tr><th>Campaign</th><th>Platform</th><th>Change</th><th>Why / result</th></tr></thead><tbody>${T.map(r=>`<tr><td>${esc(r.name||'')}</td><td>${esc(r.platform||'')}</td><td>${esc(r.action||'')}</td><td>${esc(r.note||'')}</td></tr>`).join('')}</tbody></table></div>`}
  const nx=R.latest(A,'nextPlan'),ch=R.joinA(A,'issues');h+=`<div class="r-grid2">${/^(none|nothing|no)\\.?$/i.test(String(ch).trim())?'':blk('Challenges',ch)}${bul(R.Q?'Next quarter':'Next month',nx)}</div>`;
  const lk=A.map(x=>x.a.links||'').join('\\n'),ll=linkList(lk);if(ll)h+=`<div class="r-blk r-links" style="margin-top:12px"><b class="t">Resources</b><ul class="r-list">${ll}</ul></div>`;
  h+=`</div>`}''')

# ---- email summary: needs ----
rep('''if(R.hl)t+=`\\nHighlights\\n${R.hl}\\n`;''','''if(R.overall)t+=`\\nOverall: ${R.overall}\\n`;if(R.hl)t+=`\\nHighlights\\n${R.hl}\\n`;if(R.needs.length)t+=`\\nWhat we need from you\\n${R.needs.map(x=>'• '+x).join('\\n')}\\n`;''')

# ---- CSV: answers ----
rep('''for(const m of R.months){const o=aggregate([monthData(R.c.id,m)]);for(const d of ALL)if(applies(d,R.c)&&o[d.k]!=null)rows.push([R.c.name,m,SVC[d.s],lab(d,R.c),+o[d.k].toFixed(4)])}''','''for(const m of R.months){const o=aggregate([monthData(R.c.id,m)]);for(const d of ALL)if(applies(d,R.c)&&o[d.k]!=null)rows.push([R.c.name,m,SVC[d.s],lab(d,R.c),+o[d.k].toFixed(4)]);
  (R.c.services||[]).forEach(s=>{const a=sheetAnswers(R.c.id,m,s);svcQs(s).forEach(q=>{let v=a[q.k];if(!filled(v))return;if(q.type==='rows')v=v.map(r=>Object.values(r).join(' / ')).join('; ');else if(Array.isArray(v))v=v.join('; ');rows.push([R.c.name,m,SVC[s],qLabel(q,R.c),v])})})}''')

# ---- team overview: health dot + brief + hours ----
rep('''return`<td>${st?`<div style="margin-bottom:4px">${chip(st)}</div><div class="muted">${who(assignee(c,s))}</div>`:'<span class="muted">—</span>'}</td>`}).join('')}''','''const hh=((sdoc(c.id,S.month,s)||{}).answers||{}).health;return`<td>${st?`<div style="margin-bottom:4px">${chip(st)}</div>${hh?`<div class="muted" style="font-size:12px"><span class="hdot ${HCLS[hh]}"></span>${esc(hh)}</div>`:''}<div class="muted">${who(assignee(c,s))}</div>`:'<span class="muted">—</span>'}</td>`}).join('')}''')
rep('''<div class="muted">${c.manager?who(c.manager,'Manager: '):'No manager'}</div></div></div></td>''','''<div class="muted">${c.manager?who(c.manager,'Manager: '):'No manager'}</div>${briefPct(c)<100?`<span class="chip draft" style="margin-top:4px">Brief ${briefPct(c)}%</span>`:''}</div></div></td>''')
rep('''<th>Done</th><th>Overdue</th></tr>''','''<th>Done</th><th>Overdue</th><th>Hours</th></tr>''')
rep('''let a=0,d=0,o=0;L.forEach(c=>(c.services||[]).forEach(s=>{if(assignee(c,s)===p.id){a++;const st=svcStatus(c,S.month,s);if(st==='done')d++;if(st==='late'||st==='late-p')o++}}));''','''let a=0,d=0,o=0,hr=0;L.forEach(c=>(c.services||[]).forEach(s=>{if(assignee(c,s)===p.id){a++;const st=svcStatus(c,S.month,s);if(st==='done')d++;if(st==='late'||st==='late-p')o++;hr+=num(((sdoc(c.id,S.month,s)||{}).answers||{}).hours)||0}}));''')
rep('''<td class="num" style="color:${o?'var(--bad)':'inherit'}">${o}</td></tr>`''','''<td class="num" style="color:${o?'var(--bad)':'inherit'}">${o}</td><td class="num">${hr?hr:'—'}</td></tr>`''')

# ---- entry intro wording ----
rep('''Fill in your part from GA4, Search Console, PageSpeed, Google Ads or Meta Ads Manager, then tick "My part is done". Due by ${dueLab(S.month)}.''','''Add your numbers, answer the monthly questions, then tick "My part is done". Questions marked <span class="req">*</span> are needed before you can finish. Due by ${dueLab(S.month)}.''')

# ---- brief context panel in entry ----
rep('''if(!(c.services||[]).length)h+=`<div class="note" style="margin-top:16px">This client has no services selected yet.</div>`;''','''if(!(c.services||[]).length)h+=`<div class="note" style="margin-top:16px">This client has no services selected yet.</div>`;''')
rep('''let h=`<div class="panel"><div class="row"><div><h2>${esc(c.name)} · ${mLab(S.month)}</h2>''','''const B=c.brief||{},ctx=[B.goal&&'Goal: '+B.goal,B.t_rev&&'Revenue target '+fmt(num(B.t_rev),'m',c.currency),B.t_conv&&(c.model==='lead'?'Leads':'Orders')+' target '+fmt(num(B.t_conv),'n'),B.focus&&B.focus.length&&'Client cares about: '+B.focus.join(', ')].filter(Boolean);
 let h=`<div class="panel"><div class="row"><div><h2>${esc(c.name)} · ${mLab(S.month)}</h2>${ctx.length?`<p class="muted" style="margin:6px 0 0"><b style="color:var(--ink)">Keep in mind:</b> ${esc(ctx.join(' · '))}</p>`:''}''')

open(P, 'w').write(s)
print('patched part 2')
