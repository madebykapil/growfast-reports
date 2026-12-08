p='web/index.html';s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a));s=s.replace(a,b)
js=open('tools/impact.js').read()
rep("/* ---------- exports ---------- */",js+"\n/* ---------- exports ---------- */")
css='''.chstats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:16px 0}.chstats>div{background:var(--soft);border-radius:16px;padding:12px 14px}.chstats b{display:block;font-family:var(--display);font-size:22px}.chstats span{font-size:12.5px;color:var(--mute)}
.chtabs{margin:6px 0 12px}.chtabs label{min-height:38px;padding:6px 12px;font-size:14px}.chtabs input{display:none}.chtabs label:has(input:checked){border-color:var(--work);background:color-mix(in srgb,var(--work) 12%,var(--panel))}
.chlist{display:flex;flex-direction:column;gap:10px}.chrow{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:14px;align-items:start;padding:14px;border:1px solid var(--line);border-radius:18px;background:var(--panel)}
.chrow.st-dropped{opacity:.6}.chm b{font-size:15.5px}.chmeta{font-size:12.5px;margin-top:3px;display:flex;align-items:center;gap:6px;flex-wrap:wrap}.chexp{font-size:13.5px;margin-top:6px;color:var(--ink);opacity:.85;white-space:pre-line}
.chr{display:flex;flex-direction:column;align-items:flex-end;gap:8px;text-align:right}.chnum{display:flex;align-items:center;gap:6px;font-size:13.5px;font-variant-numeric:tabular-nums}.chnum .arr{color:var(--mute)}
.upc{padding:2px 8px;border-radius:999px;background:var(--soft);font-size:12.5px}.upc.good{background:color-mix(in srgb,var(--done) 20%,transparent);color:var(--done)}.upc.bad{background:color-mix(in srgb,var(--warn) 18%,transparent);color:var(--warn)}
.prio{display:inline-flex;flex-direction:column;align-items:center;justify-content:center;min-width:64px;padding:7px 8px;border-radius:14px;font-weight:800;font-size:12.5px;line-height:1.1}.prio small{font-size:11px;font-weight:700;opacity:.75}
#ch_prio .prio{flex-direction:row;gap:6px;min-width:0;padding:3px 10px;margin-right:6px}
.prio.hi{background:var(--work);color:var(--onwork,#fff)}.prio.md{background:color-mix(in srgb,var(--work) 22%,var(--panel));color:var(--ink)}.prio.lo{background:var(--soft);color:var(--mute)}
.chip.cst{font-size:11.5px;padding:3px 9px;background:var(--soft);color:var(--ink)}.chip.cst.doing,.chip.cst.planned{background:color-mix(in srgb,var(--amber) 22%,transparent)}.chip.cst.live{background:color-mix(in srgb,var(--work) 20%,transparent)}.chip.cst.measured{background:color-mix(in srgb,var(--done) 22%,transparent)}
.chform{margin:6px 0 16px;background:var(--soft);box-shadow:none}.chform .grid{margin:0}
.icewrap{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}.icel{display:block;font-size:12.5px;font-weight:700;color:var(--mute);margin-bottom:6px}
.seg.ice{gap:4px;flex-wrap:nowrap}.seg.ice label{flex:1;flex-direction:column;gap:0;padding:6px 2px;min-height:48px;border-radius:12px;justify-content:center;text-align:center}.seg.ice input{display:none}.seg.ice b{font-size:15px}.seg.ice small{font-size:10px;font-weight:600;color:var(--mute);line-height:1.1}
.seg.ice label:has(input:checked){border-color:var(--work);background:var(--work);color:var(--onwork,#fff)}.seg.ice label:has(input:checked) small{color:inherit;opacity:.85}
.r-sub{font-size:12px;color:#6b6b80;font-weight:400}
@media(max-width:720px){.chstats{grid-template-columns:repeat(2,minmax(0,1fr))}.chrow{grid-template-columns:auto minmax(0,1fr)}.chr{grid-column:1/-1;flex-direction:row;flex-wrap:wrap;align-items:center;justify-content:flex-start;text-align:left}.icewrap{grid-template-columns:1fr}}
'''
rep(".pick{display:flex;flex-direction:column;gap:6px}",css+".pick{display:flex;flex-direction:column;gap:6px}")
# state
rep("const S={view:'',client:'',cid:'',","const S={view:'',client:'',cid:'',chEdit:null,chTab:'todo',")
rep("let CLD=[],PROJ=[],clients=[]","let CLD=[],PROJ=[],changes=[],clients=[]")
# nav + route + view
rep("['clients','Projects'],['entry','Enter data'],['report','Report']","['clients','Projects'],['entry','Enter data'],['impact','Impact'],['report','Report']")
rep("ok=['mine','team','clients','entry','report']","ok=['mine','team','clients','entry','impact','report']")
rep("v.innerHTML=S.view==='report'?viewReport():","v.innerHTML=S.view==='impact'?viewImpact():S.view==='report'?viewReport():")
# loader + realtime
rep(" summaries:async()=>{"," changes:async()=>{changes=await must(sb.from('report_changes').select('*').order('created_at'))},\n summaries:async()=>{")
rep("report_members:'team'};","report_members:'team',report_changes:'changes'};")
rep("['clients','sheets','summaries','settings','team'].forEach(loadT)","['clients','sheets','summaries','settings','team','changes'].forEach(loadT)")
# report section
rep(" if(R.needs.length)h+=`<div class=\"r-need\">"," h+=reportChanges(R);\n if(R.needs.length)h+=`<div class=\"r-need\">")
# actions
rep(" if(a==='go'){if(!leave())return;go(t.dataset.v)}",""" if(a==='go'){if(!leave())return;go(t.dataset.v)}
 else if(a==='chNew'){S.chEdit='new';S.confirm=null;touched.clear();render();chPrioLine();$('#ch_title')&&$('#ch_title').focus()}
 else if(a==='chEdit'){S.chEdit=id;S.confirm=null;touched.clear();render();chPrioLine();$('#chform')&&$('#chform').scrollIntoView({behavior:'smooth',block:'start'})}
 else if(a==='chCancel'){S.chEdit=null;S.confirm=null;touched.clear();render()}
 else if(a==='chDelAsk'){S.confirm='chdel'+id;render();chPrioLine()}
 else if(a==='chDel'){try{await must(sb.from('report_changes').delete().eq('id',id));changes=changes.filter(x=>x.id!==id);S.chEdit=null;S.confirm=null;touched.clear();toast('Change deleted');render()}catch(e){toast(errText(e))}}
 else if(a==='chSave'){const c=curClient();if(!c)return;const d=chRead(c);
  if(!d.title){toast('Say what you are changing');$('#ch_title').focus();return}
  if(!d.kpi){toast('Pick the number it should move');return}
  if(Number.isNaN(d.baseline)||Number.isNaN(d.result)){toast('Before and After must be numbers');return}
  if(['live','measured'].includes(d.status)&&!d.live_date){toast('Add the date it went live, so we can measure it');$('#ch_live').focus();return}
  t.disabled=true;try{if(id){await must(sb.from('report_changes').update(d).eq('id',id))}else{await must(sb.from('report_changes').insert(d))}
   await LOADERS.changes();S.chEdit=null;S.confirm=null;touched.clear();S.chTab=['live','measured'].includes(d.status)?'done':d.status==='dropped'?'drop':'todo';toast(id?'Change saved':'Change added. '+prio(d)[0]+' benefit.');render()}
  catch(e){toast(errText(e))}finally{t.disabled=false}}""")
open(p,'w').write(s);print('ok')
