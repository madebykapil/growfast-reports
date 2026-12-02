import re,sys
p='web/index.html';s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:60],s.count(a));s=s.replace(a,b)
# 1 CSS: neutral surface + font sets
rep(':root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}',
 ':root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}\n'
 ':root[data-surface=neutral]{--bg:light-dark(#F5F5F4,#0D0D0E);--panel:light-dark(#FFFFFF,#161617);--ink:light-dark(#111111,#FFFFFF);--mute:light-dark(#5F5F5E,#B7B7B6);--line:light-dark(#E5E5E3,#2A2A2B);--soft:light-dark(#EFEFED,#1F1F20)}\n'
 ':root[data-font=cabinet]{--display:"Cabinet Grotesk","Bricolage Grotesque",system-ui,sans-serif;--text:"Inter",system-ui,sans-serif}:root[data-font=inter]{--display:"Inter",system-ui,sans-serif;--text:"Inter",system-ui,sans-serif}')
# 2 brand helpers
rep("const brandP=()=>","const brandX=()=>(settings.brand||WS&&WS.brand||{});\nconst FONTCSS={cabinet:['https://api.fontshare.com/v2/css?f[]=cabinet-grotesk@500,700,800&display=swap','https://fonts.googleapis.com/css2?family=Inter:wght@400..700&display=swap'],inter:['https://fonts.googleapis.com/css2?family=Inter:wght@400..800&display=swap']};\nfunction loadFont(f){(FONTCSS[f]||[]).forEach(u=>{if(document.querySelector(`link[data-f=\"${u}\"]`))return;const l=document.createElement('link');l.rel='stylesheet';l.href=u;l.dataset.f=u;document.head.appendChild(l)})}\nconst printAcc=()=>{const p=brandP(),a=brandA();return hexLum(p)<=.55?p:(hexLum(a)<=.45?a:'#1B1A3A')};\nconst brandP=()=>")
rep("function applyBrand(){const r=document.documentElement.style,",
 "function applyBrand(){const X=brandX(),de=document.documentElement;\n if(X.look==='dark'||X.look==='light')de.dataset.theme=X.look;else delete de.dataset.theme;\n if(X.surface==='neutral')de.dataset.surface='neutral';else delete de.dataset.surface;\n if(FONTCSS[X.font]){loadFont(X.font);de.dataset.font=X.font}else delete de.dataset.font;\n const r=de.style,")
# 3 export accent safe on white
rep("--acc:${brandP()};--good","--acc:${printAcc()};--good")
# fonts in export
rep('<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500..800&family=Instrument+Sans:wght@400..700&display=swap" rel="stylesheet"><style>',
 '<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500..800&family=Instrument+Sans:wght@400..700&display=swap" rel="stylesheet">${(FONTCSS[brandX().font]||[]).map(u=>`<link href="${u}" rel="stylesheet">`).join(\'\')}<style>${brandX().font===\'cabinet\'?\':root{--display:"Cabinet Grotesk",system-ui,sans-serif}body{font-family:Inter,system-ui,sans-serif!important}\':brandX().font===\'inter\'?\':root{--display:Inter,system-ui,sans-serif}body{font-family:Inter,system-ui,sans-serif!important}\':\'\'}')
# 4 brand panel controls
rep('''<div class="f"><label>Quick picks</label>''','''<div class="f"><label for="br_look">Look</label><select id="br_look"><option value="">Follow device (light/dark)</option><option value="light"${brandX().look==='light'?' selected':''}>Always light</option><option value="dark"${brandX().look==='dark'?' selected':''}>Always dark</option></select></div><div class="f"><label for="br_surf">Background</label><select id="br_surf"><option value="">Soft lavender</option><option value="neutral"${brandX().surface==='neutral'?' selected':''}>Neutral (black / white)</option></select></div><div class="f"><label for="br_font">Font</label><select id="br_font"><option value="">Bricolage + Instrument (default)</option><option value="cabinet"${brandX().font==='cabinet'?' selected':''}>Cabinet Grotesk + Inter</option><option value="inter"${brandX().font==='inter'?' selected':''}>Inter</option></select></div><div class="f"><label>Quick picks</label>''')
rep("update({brand:{primary:p,accent:c}})","update({brand:{primary:p,accent:c,look:$('#br_look').value||null,surface:$('#br_surf').value||null,font:$('#br_font').value||null}})")
rep('<button class="btn pri" data-a="saveBrand">Save colours</button>','<button class="btn pri" data-a="saveBrand">Save branding</button>')
rep("toast('Colours saved')","toast('Branding saved')")
open(p,'w').write(s);print('ok')
