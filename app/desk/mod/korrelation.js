/* Analyst-Desk · Modul „Korrelation & Sektoren“ (19.12.2026)
   Korrelationsmatrix der täglichen Renditen (Schlusskurse aus kurse/<T>.json) als Heatmap mit Cluster-Ordnung,
   Paar-Detail mit Streudiagramm, Regressionsgerade, Beta und rollierender Korrelation, Sektor-Mittelwerte
   (Auswahl oder ganzes Universum) und Klumpenrisiko des Papierdepots (quant.papier, offene Positionen).
   Nur lokale Dateien, höchstens 6 Kursdateien gleichzeitig, Zwischenspeicher je Sitzung. Keine Anlageberatung. */
(function(){
'use strict';
const KEY='desk-korrelation',MAXSEL=40,MINN=20,ROLL=20;
const MINUS='\u2212';
const nfc={};
const nf=(v,d)=>{if(!isFinite(v))return '–';if(Math.abs(v)<0.5*Math.pow(10,-d))v=0;if(!nfc[d])nfc[d]=new Intl.NumberFormat('de-DE',{minimumFractionDigits:d,maximumFractionDigits:d});return nfc[d].format(v).replace('-',MINUS)};
const pc=(v,d=1,sg)=>!isFinite(v)?'–':(sg&&v>0?'+':'')+nf(v*100,d)+' %';
const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const ic=n=>'<svg class="ic" aria-hidden="true"><use href="#i-'+n+'"/></svg>';

/* ---------- Kursdateien: gemeinsamer Lader (max. 6 parallel, Zwischenspeicher) ---------- */
const KL=window.deskKurseLader||(window.deskKurseLader=(function(){const C={},P={},Q=[];let act=0;
  function pump(){while(act<6&&Q.length){const [t,res]=Q.shift();act++;
    fetch('kurse/'+encodeURIComponent(t)+'.json').then(r=>r.ok?r.json():null).catch(()=>null).then(k=>{act--;C[t]=Array.isArray(k)?k:null;res(C[t]);pump()})}}
  return {get(t){if(t in C)return Promise.resolve(C[t]);if(P[t])return P[t];return P[t]=new Promise(res=>{Q.push([t,res]);pump()})},cache:C}})());
function loadAll(ts,prog){let done=0;return Promise.all(ts.map(t=>KL.get(t).then(k=>{done++;if(prog)prog(done,ts.length);return k})))}

/* ---------- Rechnen ---------- */
function rets(k){const m=new Map();if(!k)return m;let pc0=null;for(const r of k){const c=+r[1];if(!(c>0)){continue}if(pc0>0)m.set(r[0],c/pc0-1);pc0=c}return m}
function stats(a,b){/* a,b: Float64Array mit NaN für fehlend */let n=0,sx=0,sy=0;for(let i=0;i<a.length;i++){const x=a[i],y=b[i];if(x===x&&y===y){n++;sx+=x;sy+=y}}
  if(n<3)return {n,r:NaN,beta:NaN,alpha:NaN};const mx=sx/n,my=sy/n;let sxx=0,syy=0,sxy=0;
  for(let i=0;i<a.length;i++){const x=a[i],y=b[i];if(x===x&&y===y){const dx=x-mx,dy=y-my;sxx+=dx*dx;syy+=dy*dy;sxy+=dx*dy}}
  const r=sxx>0&&syy>0?sxy/Math.sqrt(sxx*syy):NaN,beta=sxx>0?sxy/sxx:NaN;return {n,r,beta,alpha:my-beta*mx,sx:Math.sqrt(sxx/(n-1)),sy:Math.sqrt(syy/(n-1))}}
function grid(ts,tage){/* Fenster: letzte `tage` US-Handelstage (Kalender SPY); Raster = Vereinigung aller Renditedaten im Fenster */
  const spy=KL.cache.SPY;let cut='0000';if(spy&&spy.length>tage)cut=spy[spy.length-1-tage][0];
  const R={},ds=new Set();ts.forEach(t=>{R[t]=rets(KL.cache[t]);R[t].forEach((v,d)=>{if(d>cut)ds.add(d)})});
  const dates=[...ds].sort(),V={};ts.forEach(t=>{const a=new Float64Array(dates.length);dates.forEach((d,i)=>{const v=R[t].get(d);a[i]=v==null?NaN:v});V[t]=a});
  return {dates,V,cut}}
function matrix(ts,G){const n=ts.length,C=[],S=[];for(let i=0;i<n;i++){C.push(new Array(n).fill(NaN));S.push(new Array(n).fill(null))}
  for(let i=0;i<n;i++){C[i][i]=1;for(let j=i+1;j<n;j++){const s=stats(G.V[ts[i]],G.V[ts[j]]);S[i][j]=S[j][i]=s;if(s.n>=MINN)C[i][j]=C[j][i]=s.r}}return {C,S}}
function clusterOrder(C,idx){/* agglomerativ, mittlere Verknüpfung auf 1 − ρ; Ausrichtung der Teilbäume so, dass ähnliche Enden aneinanderstoßen */
  if(idx.length<3)return idx.slice();const dd=(i,j)=>{const v=C[i][j];return isFinite(v)?1-v:1.2};
  let cl=idx.map(i=>[i]);
  const avg=(a,b)=>{let s=0;for(const i of a)for(const j of b)s+=dd(i,j);return s/(a.length*b.length)};
  while(cl.length>1){let bi=0,bj=1,bd=Infinity;for(let i=0;i<cl.length;i++)for(let j=i+1;j<cl.length;j++){const x=avg(cl[i],cl[j]);if(x<bd){bd=x;bi=i;bj=j}}
    const A=cl[bi],B=cl[bj],rA=A.slice().reverse(),rB=B.slice().reverse();
    const opts=[[A,B],[A,rB],[rA,B],[rA,rB]];let best=opts[0],bv=Infinity;opts.forEach(([x,y])=>{const v=dd(x[x.length-1],y[0]);if(v<bv){bv=v;best=[x,y]}});
    const m=best[0].concat(best[1]);cl.splice(bj,1);cl[bi]=m}
  return cl[0]}

/* ---------- Daten ---------- */
let U=null,UM={},RAD={},SEK=[];
function base(){const D=window.D||{},q=D.quant||{};U=(D.universe||[]).slice();UM={};U.forEach(u=>UM[u.ticker]=u);RAD={};(q.radar||[]).forEach(r=>RAD[r.ticker]=r);
  const c=new Map();U.forEach(u=>{if(u.sector&&u.sector!=='ETF')c.set(u.sector,(c.get(u.sector)||0)+1)});SEK=[...c.entries()].sort((a,b)=>b[1]-a[1])}
function papierOffen(){const P=((window.D||{}).quant||{}).papier||{};return (P.positionen||[]).filter(p=>p.status==='offen'&&UM[p.ticker])}
function deskAuswahl(){const K=((window.D||{}).quant||{}).korrelation||{};return (K.werte||[]).filter(t=>UM[t])}
function sektorWerte(s){return U.filter(u=>u.sector===s&&u.status!=='benchmark').map(u=>u.ticker).sort((a,b)=>((RAD[b]||{}).umsatz_usd_20d||0)-((RAD[a]||{}).umsatz_usd_20d||0))}

/* ---------- CSS ---------- */
const CSS=`
.ko{--ko-pos:var(--acc);--ko-neg:var(--ochre);display:grid;gap:14px;color:var(--ink);font-size:14px;min-width:0}
.ko *{box-sizing:border-box}
.ko-pan{background:var(--pan);border:1px solid var(--line);border-radius:var(--r);padding:14px 16px;min-width:0}
.ko-hd{display:flex;align-items:baseline;gap:8px 14px;flex-wrap:wrap;margin:0 0 10px}
.ko-hd h3{font:650 16px/1.25 var(--fd,inherit);margin:0;letter-spacing:-.01em}
.ko-mut{color:var(--mut);font-size:12.5px}
.ko-row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.ko-btn{font:inherit;font-size:13px;line-height:1.3;color:var(--ink);background:var(--pan);border:1px solid var(--line);border-radius:var(--r2);padding:5px 10px;cursor:pointer;display:inline-flex;align-items:center;gap:6px}
.ko-btn:hover{border-color:var(--acc)}
.ko-btn .ic{width:15px;height:15px}
.ko-btn:focus-visible,.ko input:focus-visible,.ko select:focus-visible{outline:2px solid var(--acc);outline-offset:1px}
.ko-seg{display:inline-flex;border:1px solid var(--line);border-radius:var(--r2);overflow:hidden}
.ko-seg button{font:inherit;font-size:13px;background:var(--pan);color:var(--mut);border:0;border-left:1px solid var(--line);padding:5px 10px;cursor:pointer}
.ko-seg button:first-child{border-left:0}
.ko-seg button[aria-pressed=true]{background:color-mix(in srgb,var(--acc) 12%,var(--pan));color:var(--ink);font-weight:600}
.ko-sel{font:inherit;font-size:13px;color:var(--ink);background:var(--pan);border:1px solid var(--line);border-radius:var(--r2);padding:5px 8px;max-width:100%}
.ko-srch{position:relative;flex:1 1 220px;max-width:320px}
.ko-srch input{width:100%;font:inherit;font-size:13.5px;color:var(--ink);background:var(--pan);border:1px solid var(--line);border-radius:var(--r2);padding:6px 9px}
.ko-sug{position:absolute;left:0;right:0;top:calc(100% + 3px);z-index:30;background:var(--pan);border:1px solid var(--line);border-radius:var(--r2);max-height:280px;overflow:auto;display:none}
.ko-sug button{display:flex;width:100%;gap:8px;align-items:baseline;text-align:left;font:inherit;font-size:13px;background:none;border:0;border-bottom:1px solid var(--line);color:var(--ink);padding:6px 9px;cursor:pointer}
.ko-sug button:last-child{border-bottom:0}
.ko-sug button:hover,.ko-sug button.on{background:var(--pan2)}
.ko-sug b{min-width:64px}
.ko-sug span{color:var(--mut);font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.ko-chips{display:flex;flex-wrap:wrap;gap:5px;margin-top:10px}
.ko-chip{display:inline-flex;align-items:center;gap:3px;font-size:12.5px;border:1px solid var(--line);border-radius:var(--r2);padding:2px 3px 2px 7px;background:var(--pan2)}
.ko-chip a{color:var(--ink);text-decoration:none;font-weight:600}
.ko-chip button{background:none;border:0;color:var(--mut);cursor:pointer;padding:0 2px;line-height:1;display:inline-flex}
.ko-chip button:hover{color:var(--brick)}
.ko-chip .ic{width:13px;height:13px}
.ko-main{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(300px,1fr);gap:14px;align-items:start}
.ko-hm{display:block;width:100%;height:auto;user-select:none}
.ko-hm text,.ko-pv text,.ko-sm text{font-size:10.5px;fill:var(--mut);font-family:inherit}
.ko-hm .ko-lx.on,.ko-hm .ko-ly.on{fill:var(--ink);font-weight:700}
.ko-hm rect.c{cursor:pointer}
.ko-leg{display:flex;align-items:center;gap:8px;font-size:12px;color:var(--mut);margin-top:8px;flex-wrap:wrap}
.ko-leg i{display:inline-block;width:160px;height:8px;border:1px solid var(--line);border-radius:2px;background:linear-gradient(90deg,color-mix(in srgb,var(--ko-neg) 90%,var(--pan)),var(--pan) 50%,color-mix(in srgb,var(--ko-pos) 90%,var(--pan)))}
html[data-skin=term] .ko{--ko-neg:var(--ink)}
.ko-tip{position:fixed;z-index:60;pointer-events:none;background:var(--pan);color:var(--ink);border:1px solid var(--line);border-radius:var(--r2);padding:7px 9px;font-size:12.5px;line-height:1.4;max-width:270px;display:none}
.ko-kv{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1px;background:var(--line);border:1px solid var(--line);border-radius:var(--r2);overflow:hidden;margin:8px 0 10px}
.ko-kv div{background:var(--pan);padding:7px 9px;min-width:0}
.ko-kv span{display:block;font-size:11.5px;color:var(--mut)}
.ko-kv b{font:650 17px/1.2 var(--fd,inherit);font-variant-numeric:tabular-nums}
.ko-pv{display:block;width:100%;height:auto}
.ko-cap{font-size:12px;color:var(--mut);margin:2px 0 8px}
.ko-t{width:100%;border-collapse:collapse;font-size:13px}
.ko-t th{text-align:right;font-weight:600;font-size:12px;color:var(--mut);padding:6px 8px;border-bottom:1px solid var(--line);white-space:nowrap}
.ko-t td{text-align:right;padding:6px 8px;border-bottom:1px solid var(--line);font-variant-numeric:tabular-nums;white-space:nowrap}
.ko-t th:first-child,.ko-t td:first-child{text-align:left}
.ko-t tr:last-child td{border-bottom:0}
.ko-t a{color:var(--ink);font-weight:650;text-decoration:none}
.ko-tw{overflow-x:auto}
.ko-bar{display:inline-block;height:8px;border-radius:2px;vertical-align:middle}
.ko-warn{border:1px solid color-mix(in srgb,var(--ochre) 60%,var(--line));background:color-mix(in srgb,var(--ochre) 9%,var(--pan));border-radius:var(--r2);padding:9px 11px;display:flex;gap:9px;align-items:flex-start;font-size:13.5px;margin-bottom:10px}
.ko-warn .ic{color:var(--ochre);flex:none;margin-top:1px}
.ko-okb{border:1px solid var(--line);background:var(--pan2);border-radius:var(--r2);padding:9px 11px;display:flex;gap:9px;align-items:flex-start;font-size:13.5px;margin-bottom:10px}
.ko-okb .ic{color:var(--mut);flex:none;margin-top:1px}
.ko-two{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:16px}
.ko-note{font-size:12px;color:var(--mut);margin:0;line-height:1.5}
.ko-prog{font-size:12.5px;color:var(--mut);padding:24px 0}
@media (max-width:900px){.ko-main,.ko-two{grid-template-columns:1fr}}
@media (max-width:640px){.ko-pan{padding:12px 11px}.ko-kv{grid-template-columns:repeat(2,minmax(0,1fr))}.ko-srch{max-width:none}}
`;
function css(){if(!document.getElementById('mod-korrelation-css')){const s=document.createElement('style');s.id='mod-korrelation-css';s.textContent=CSS;document.head.appendChild(s)}}
const heat=r=>!isFinite(r)?'var(--pan2)':r>=0?'color-mix(in srgb,var(--ko-pos) '+Math.round(6+Math.min(1,r)*84)+'%,var(--pan))':'color-mix(in srgb,var(--ko-neg) '+Math.round(6+Math.min(1,-r)*84)+'%,var(--pan))';
const heatInk=r=>isFinite(r)&&Math.abs(r)>.6?'var(--pan)':'var(--ink)';

/* ---------- Zustand ---------- */
let st=null;
function load(){let x=null;try{x=JSON.parse(localStorage.getItem(KEY)||'null')}catch(e){}
  const s={sel:deskAuswahl(),tage:120,ord:'cluster',paar:null};if(!s.sel.length)s.sel=papierOffen().map(p=>p.ticker).concat(['SPY']);
  if(x){if(Array.isArray(x.sel))s.sel=x.sel.filter(t=>UM[t]).slice(0,MAXSEL);if([60,120,250].includes(x.tage))s.tage=x.tage;if(['cluster','auswahl','sektor'].includes(x.ord))s.ord=x.ord}return s}
function save(){try{localStorage.setItem(KEY,JSON.stringify({sel:st.sel,tage:st.tage,ord:st.ord}))}catch(e){}}

function render(el){
  if(!window.D||!window.D.universe){el.innerHTML='<p class="ko-note">Daten werden geladen …</p>';window.addEventListener('desk-data',()=>render(el),{once:true});return}
  css();base();st=load();{const a=window.deskWzArg;if(a&&a.mod==='korrelation'&&a.tk&&UM[a.tk]){window.deskWzArg=null;st.sel=[a.tk].concat(st.sel.filter(t=>t!==a.tk)).slice(0,MAXSEL);st.paar=null}}
  if(el._ko)el._ko.abort();const ac=new AbortController();el._ko=ac;const on=(t,ev,f,o)=>t.addEventListener(ev,f,Object.assign({signal:ac.signal},o||{}));
  const gen={n:0};
  el.innerHTML='<div class="ko">'+
   '<div class="ko-pan"><div class="ko-hd"><h3>Auswahl</h3><span class="ko-mut">bis '+MAXSEL+' Werte · Tagesrenditen aus den Schlusskursen</span></div>'+
    '<div class="ko-row"><div class="ko-srch"><input type="search" data-r="q" placeholder="Wert hinzufügen: Ticker oder Name" autocomplete="off" aria-label="Wert hinzufügen"><div class="ko-sug" data-r="sug" role="listbox"></div></div>'+
    '<select class="ko-sel" data-r="sek" aria-label="Sektor wählen"><option value="">Sektor …</option>'+SEK.map(([s,n])=>'<option value="'+esc(s)+'">'+esc(s)+' ('+n+')</option>').join('')+'</select>'+
    '<button type="button" class="ko-btn" data-act="papier">'+ic('wallet')+'Papierdepot</button><button type="button" class="ko-btn" data-act="desk">'+ic('eye')+'Desk-Auswahl</button>'+
    '<button type="button" class="ko-btn" data-act="spy">+ SPY</button><button type="button" class="ko-btn" data-act="leer">'+ic('x')+'leeren</button></div>'+
    '<div class="ko-row" style="margin-top:10px"><span class="ko-mut">Zeitraum</span><div class="ko-seg" data-r="tage">'+[60,120,250].map(t=>'<button type="button" data-tage="'+t+'">'+t+' Tage</button>').join('')+'</div>'+
    '<span class="ko-mut" style="margin-left:6px">Ordnung</span><div class="ko-seg" data-r="ord"><button type="button" data-ord="cluster">Cluster</button><button type="button" data-ord="sektor">Sektor</button><button type="button" data-ord="auswahl">Auswahl</button></div></div>'+
    '<div class="ko-chips" data-r="chips"></div></div>'+
   '<div class="ko-main"><div class="ko-pan"><div class="ko-hd"><h3>Korrelationsmatrix</h3><span class="ko-mut" data-r="hmsub"></span></div><div data-r="hm"></div></div>'+
    '<div class="ko-pan" data-r="paar"></div></div>'+
   '<div class="ko-pan"><div class="ko-hd"><h3>Sektoren</h3><span class="ko-mut">Ø Korrelation innerhalb eines Sektors gegen Ø zu anderen Sektoren</span></div><div data-r="sekt"></div></div>'+
   '<div class="ko-pan"><div class="ko-hd"><h3>Klumpenrisiko im Papierdepot</h3><span class="ko-mut">offene Positionen aus <code>quant.papier</code></span></div><div data-r="pd"></div></div>'+
   '<p class="ko-note">Methode: einfache Tagesrenditen aus Schlusskursen (Yahoo, <code>kurse/&lt;Ticker&gt;.json</code>), Pearson-Korrelation über die gemeinsamen Handelstage im Fenster (letzte N US-Handelstage, Kalender SPY); Paare mit weniger als '+MINN+' gemeinsamen Tagen bleiben leer. Beta = Steigung der Regression der Tagesrendite des zweiten Werts auf die des ersten. Europäische und US-Werte schließen zu unterschiedlichen Uhrzeiten – ihre Tageskorrelation ist dadurch systematisch zu niedrig. Kurse in Handelswährung, ohne Währungseffekt. Vergangene Korrelation sagt künftige nur ungefähr voraus.</p>'+
   '<div class="ko-tip" data-r="tip"></div></div>';
  const $=s=>el.querySelector(s),tip=$('[data-r=tip]');
  let M=null,ORD=[],G=null;

  function chips(){$('[data-r=chips]').innerHTML=st.sel.length?st.sel.map(t=>'<span class="ko-chip"><a href="#wert/'+encodeURIComponent(t)+'" title="'+esc((UM[t]||{}).name||'')+'">'+esc(t)+'</a><button type="button" data-del="'+esc(t)+'" aria-label="'+esc(t)+' entfernen">'+ic('x')+'</button></span>').join(''):'<span class="ko-mut">Noch keine Werte gewählt.</span>';
    el.querySelectorAll('[data-tage]').forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.tage===st.tage)));
    el.querySelectorAll('[data-ord]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.ord===st.ord)))}

  async function compute(){const my=++gen.n;save();chips();
    const ts=st.sel.slice();if(ts.length<2){$('[data-r=hm]').innerHTML='<p class="ko-prog">Mindestens zwei Werte wählen.</p>';$('[data-r=paar]').innerHTML='';$('[data-r=hmsub]').textContent='';sekt(null);return}
    $('[data-r=hm]').innerHTML='<p class="ko-prog" data-r="prog">Lade Kursdateien …</p>';
    await loadAll(['SPY'].concat(ts),(d,n)=>{const p=$('[data-r=prog]');if(p&&my===gen.n)p.textContent='Lade Kursdateien '+d+' / '+n+' …'});
    if(my!==gen.n)return;
    const ok=ts.filter(t=>KL.cache[t]&&KL.cache[t].length>2),miss=ts.filter(t=>!ok.includes(t));
    G=grid(ok,st.tage);M=matrix(ok,G);M.ts=ok;
    const idx=ok.map((_,i)=>i);
    ORD=st.ord==='cluster'?clusterOrder(M.C,idx):st.ord==='sektor'?idx.slice().sort((a,b)=>String((UM[ok[a]]||{}).sector).localeCompare(String((UM[ok[b]]||{}).sector),'de')||a-b):idx;
    $('[data-r=hmsub]').textContent=ok.length+' Werte · '+st.tage+' Handelstage ab '+(G.cut>'0000'?fd(next(G.dates,G.cut)):'–')+(miss.length?' · ohne Kursdatei: '+miss.join(', '):'');
    heatmap();
    if(!st.paar||!ok.includes(st.paar[0])||!ok.includes(st.paar[1])){let b=null,bv=-2;for(let i=0;i<ok.length;i++)for(let j=i+1;j<ok.length;j++){const v=M.C[i][j];if(isFinite(v)&&v>bv&&ok[i]!=='SPY'&&ok[j]!=='SPY'){bv=v;b=[ok[i],ok[j]]}}st.paar=b||[ok[0],ok[1]]}
    paar();sekt(null)}
  const next=(ds,c)=>ds.find(d=>d>c)||c;
  const fd=d=>d?d.slice(8,10)+'.'+d.slice(5,7)+'.'+d.slice(0,4):'–';

  /* --- Heatmap --- */
  let HM=null;
  function heatmap(){const box=$('[data-r=hm]'),ts=M.ts,n=ts.length,W0=Math.max(300,box.clientWidth||600);
    const lw=n>25?50:58,top=n>25?50:58,cs=Math.max(8,Math.min(40,Math.floor((W0-lw-34)/n))),W=lw+cs*n+34,H=top+cs*n+4,fs=cs<14?8.5:10.5;
    let s='';ORD.forEach((ii,c)=>{const t=ts[ii];s+='<text class="ko-lx" data-c="'+c+'" transform="translate('+(lw+c*cs+cs/2+3)+','+(top-5)+') rotate(-60)" style="font-size:'+fs+'px">'+esc(t)+'</text>';
      s+='<text class="ko-ly" data-r2="'+c+'" x="'+(lw-5)+'" y="'+(top+c*cs+cs/2+3.5)+'" text-anchor="end" style="font-size:'+fs+'px">'+esc(t)+'</text>'});
    ORD.forEach((ii,r)=>ORD.forEach((jj,c)=>{const v=M.C[ii][jj],x=lw+c*cs,y=top+r*cs;
      s+='<rect class="c" data-i="'+ii+'" data-j="'+jj+'" x="'+x+'" y="'+y+'" width="'+(cs-1)+'" height="'+(cs-1)+'" style="fill:'+(ii===jj?'var(--pan2)':heat(v))+'"/>';
      if(cs>=24&&ii!==jj&&isFinite(v))s+='<text x="'+(x+cs/2-.5)+'" y="'+(y+cs/2+3.5)+'" text-anchor="middle" style="font-size:'+(cs>=34?10.5:cs>=28?9.5:8.5)+'px;fill:'+heatInk(v)+';pointer-events:none">'+nf(v,2).replace(/^0,/,',').replace(MINUS+'0,',MINUS+',')+'</text>'}));
    s+='<rect data-r="hl" x="0" y="0" width="0" height="0" fill="none" stroke="var(--ink)" stroke-width="1.5" style="pointer-events:none;display:none"/>';
    s+='<rect data-r="sel" x="0" y="0" width="0" height="0" fill="none" stroke="var(--ink)" stroke-width="2" style="pointer-events:none;display:none"/>';
    box.innerHTML='<svg class="ko-hm" data-r="svg" viewBox="0 0 '+W+' '+H+'" style="max-width:'+W+'px" role="img" aria-label="Korrelationsmatrix">'+s+'</svg>'+
      '<div class="ko-leg"><span>'+MINUS+'1</span><i></i><span>+1</span><span>· Zelle antippen für das Paar-Detail'+(cs<24?' · Werte beim Überfahren':'')+'</span></div>';
    HM={lw,top,cs,pos:{}};ORD.forEach((ii,k)=>HM.pos[ii]=k);markSel()}
  function markSel(){if(!HM||!st.paar)return;const s=el.querySelector('[data-r=sel]');if(!s)return;const i=M.ts.indexOf(st.paar[0]),j=M.ts.indexOf(st.paar[1]);if(i<0||j<0){s.style.display='none';return}
    s.setAttribute('x',HM.lw+HM.pos[j]*HM.cs-.5);s.setAttribute('y',HM.top+HM.pos[i]*HM.cs-.5);s.setAttribute('width',HM.cs);s.setAttribute('height',HM.cs);s.style.display=''}

  /* --- Paar-Detail --- */
  function paar(){const box=$('[data-r=paar]');if(!st.paar||!G){box.innerHTML='';return}
    const [a,b]=st.paar,A=G.V[a],B=G.V[b];if(!A||!B){box.innerHTML='';return}
    const s=stats(A,B),inv=stats(B,A),nmA=(UM[a]||{}).name||a,nmB=(UM[b]||{}).name||b;
    const pts=[];for(let i=0;i<A.length;i++)if(A[i]===A[i]&&B[i]===B[i])pts.push([A[i],B[i],G.dates[i]]);
    const W=Math.max(280,Math.min(520,(box.clientWidth||420)-32)),H=Math.round(W*.78),L=46,R=10,T=10,Bm=30;
    const q=(arr)=>{const x=arr.map(Math.abs).sort((p,q)=>p-q);return x.length?Math.max(.01,x[Math.floor((x.length-1)*.99)]*1.08):.05};
    const mx=q(pts.map(p=>p[0])),my=q(pts.map(p=>p[1]));
    const X=v=>L+(Math.max(-mx,Math.min(mx,v))+mx)/(2*mx)*(W-L-R),Y=v=>T+(1-(Math.max(-my,Math.min(my,v))+my)/(2*my))*(H-T-Bm);
    let g='';const tk=(m)=>{const st0=m>.08?.04:m>.04?.02:m>.02?.01:.005,r=[];for(let v=-Math.floor(m/st0)*st0;v<=m+1e-9;v+=st0)r.push(Math.abs(v)<1e-9?0:v);return r};
    tk(mx).forEach(v=>{g+='<line x1="'+X(v).toFixed(1)+'" x2="'+X(v).toFixed(1)+'" y1="'+T+'" y2="'+(H-Bm)+'" stroke="var(--line)"'+(v===0?' stroke-width="1.5"':'')+'/><text x="'+X(v).toFixed(1)+'" y="'+(H-Bm+14)+'" text-anchor="middle">'+pc(v,0)+'</text>'});
    tk(my).forEach(v=>{g+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+Y(v).toFixed(1)+'" y2="'+Y(v).toFixed(1)+'" stroke="var(--line)"'+(v===0?' stroke-width="1.5"':'')+'/><text x="'+(L-5)+'" y="'+(Y(v)+3.5).toFixed(1)+'" text-anchor="end">'+pc(v,0)+'</text>'});
    g+='<text x="'+(W-R)+'" y="'+(H-3)+'" text-anchor="end" style="fill:var(--ink)">'+esc(a)+' →</text><text x="'+(L+4)+'" y="'+(T+11)+'" style="fill:var(--ink)">↑ '+esc(b)+'</text>';
    const dots=pts.map((p,i)=>'<circle data-k="'+i+'" cx="'+X(p[0]).toFixed(1)+'" cy="'+Y(p[1]).toFixed(1)+'" r="2.8" fill="var(--acc)" fill-opacity=".55"/>').join('');
    let line='';if(isFinite(s.beta)){const x0=-mx,x1=mx;line='<line x1="'+X(x0).toFixed(1)+'" y1="'+Y(s.alpha+s.beta*x0).toFixed(1)+'" x2="'+X(x1).toFixed(1)+'" y2="'+Y(s.alpha+s.beta*x1).toFixed(1)+'" stroke="var(--ink)" stroke-width="1.6"/>'}
    /* rollierende Korrelation */
    const rc=[];for(let i=0;i<pts.length;i++){if(i+1<ROLL)continue;const sa=new Float64Array(ROLL),sb=new Float64Array(ROLL);for(let k=0;k<ROLL;k++){sa[k]=pts[i-ROLL+1+k][0];sb[k]=pts[i-ROLL+1+k][1]}rc.push([pts[i][2],stats(sa,sb).r])}
    const RW=W,RH=118,rl=30,rt=8,rb=20,RX=i=>rl+i/(Math.max(1,rc.length-1))*(RW-rl-8),RY=v=>rt+(1-(v+1)/2)*(RH-rt-rb);
    let rg='';[-1,-.5,0,.5,1].forEach(v=>{rg+='<line x1="'+rl+'" x2="'+(RW-8)+'" y1="'+RY(v)+'" y2="'+RY(v)+'" stroke="var(--line)"'+(v===0?' stroke-width="1.5"':'')+'/><text x="'+(rl-4)+'" y="'+(RY(v)+3.5)+'" text-anchor="end">'+nf(v,1).replace(',0','')+'</text>'});
    if(isFinite(s.r))rg+='<line x1="'+rl+'" x2="'+(RW-8)+'" y1="'+RY(s.r).toFixed(1)+'" y2="'+RY(s.r).toFixed(1)+'" stroke="var(--mut)" stroke-dasharray="4 3"/>';
    if(rc.length>1){rg+='<polyline fill="none" stroke="var(--acc)" stroke-width="1.8" points="'+rc.map((p,i)=>isFinite(p[1])?RX(i).toFixed(1)+','+RY(p[1]).toFixed(1):'').filter(Boolean).join(' ')+'"/>';
      rg+='<text x="'+rl+'" y="'+(RH-5)+'">'+fd(rc[0][0])+'</text><text x="'+(RW-8)+'" y="'+(RH-5)+'" text-anchor="end">'+fd(rc[rc.length-1][0])+'</text>'}
    box.innerHTML='<div class="ko-hd"><h3><a href="#wert/'+encodeURIComponent(a)+'" style="color:inherit">'+esc(a)+'</a> und <a href="#wert/'+encodeURIComponent(b)+'" style="color:inherit">'+esc(b)+'</a></h3>'+
      '<button type="button" class="ko-btn" data-act="tausch" title="Achsen tauschen">'+ic('arrow-up-down')+'tauschen</button></div>'+
      '<div class="ko-mut">'+esc(nmA)+' ('+esc((UM[a]||{}).sector||'–')+') · '+esc(nmB)+' ('+esc((UM[b]||{}).sector||'–')+')</div>'+
      '<div class="ko-kv"><div><span>Korrelation ρ</span><b>'+nf(s.r,2)+'</b></div><div><span>Beta '+esc(b)+' auf '+esc(a)+'</span><b>'+nf(s.beta,2)+'</b></div><div><span>Bestimmtheit R²</span><b>'+nf(s.r*s.r,2)+'</b></div><div><span>Gemeinsame Tage</span><b>'+s.n+'</b></div></div>'+
      '<svg class="ko-pv" data-r="psv" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Tagesrenditen '+esc(a)+' gegen '+esc(b)+'">'+g+dots+line+'<circle data-r="phl" r="5" fill="none" stroke="var(--ink)" stroke-width="1.5" style="display:none"/></svg>'+
      '<p class="ko-cap">Tagesrenditen, Linie = Regression ('+esc(b)+' = '+pc(s.alpha,2,true)+' + '+nf(s.beta,2)+' · '+esc(a)+'). Umgekehrt: Beta '+esc(a)+' auf '+esc(b)+' = '+nf(inv.beta,2)+'. Tagesvola '+esc(a)+' '+pc(s.sx,1)+', '+esc(b)+' '+pc(s.sy,1)+'.</p>'+
      '<div class="ko-mut" style="margin-top:4px">Rollierende Korrelation ('+ROLL+' Tage), gestrichelt = ganzes Fenster</div>'+
      '<svg class="ko-pv" viewBox="0 0 '+RW+' '+RH+'" role="img" aria-label="rollierende Korrelation">'+rg+'</svg>';
    box._pts=pts;markSel()}

  /* --- Sektoren --- */
  let UNI={};
  function sektTab(ts,C){/* Ø innerhalb / zwischen je Sektor */const by={};ts.forEach((t,i)=>{const s=(UM[t]||{}).sector||'–';if(s==='ETF')return;(by[s]=by[s]||[]).push(i)});
    const S=Object.keys(by),rows=S.map(s=>{let wi=0,wn=0,bi=0,bn=0;by[s].forEach(i=>{ts.forEach((_,j)=>{if(i===j)return;const v=C[i][j];if(!isFinite(v))return;const sj=(UM[ts[j]]||{}).sector||'–';if(sj==='ETF')return;if(sj===s){wi+=v;wn++}else{bi+=v;bn++}})});
      return {s,n:by[s].length,inn:wn?wi/wn:NaN,aus:bn?bi/bn:NaN}});
    const SM=S.map(a=>S.map(b=>{let x=0,c=0;by[a].forEach(i=>by[b].forEach(j=>{if(i===j)return;const v=C[i][j];if(isFinite(v)){x+=v;c++}}));return c?x/c:NaN}));
    return {rows:rows.sort((x,y)=>(isFinite(y.inn)?y.inn:-9)-(isFinite(x.inn)?x.inn:-9)),S,SM}}
  function sektHTML(T,titel){if(!T.rows.length)return '<p class="ko-mut">Keine Aktien in der Auswahl.</p>';
    const bar=v=>isFinite(v)?'<span class="ko-bar" style="width:'+Math.round(Math.abs(v)*70)+'px;background:'+(v>=0?'var(--ko-pos)':'var(--ko-neg)')+'"></span> ':'';
    const tab='<div class="ko-tw"><table class="ko-t"><thead><tr><th>Sektor</th><th>Werte</th><th>Ø innerhalb</th><th>Ø zu anderen</th><th>Abstand</th></tr></thead><tbody>'+
      T.rows.map(r=>'<tr><td>'+esc(r.s)+'</td><td>'+r.n+'</td><td>'+bar(r.inn)+nf(r.inn,2)+'</td><td>'+nf(r.aus,2)+'</td><td>'+(isFinite(r.inn)&&isFinite(r.aus)?(r.inn-r.aus>0?'+':'')+nf(r.inn-r.aus,2):'–')+'</td></tr>').join('')+'</tbody></table></div>';
    let hm='';const n=T.S.length;if(n>=2){const cs=Math.max(14,Math.min(34,Math.floor(300/n))),lw=96,top=78,W=lw+cs*n+44,H=top+cs*n+2;let s='';
      const ord=T.rows.map(r=>T.S.indexOf(r.s));
      ord.forEach((ii,c)=>{s+='<text transform="translate('+(lw+c*cs+cs/2+3)+','+(top-5)+') rotate(-60)">'+esc(T.S[ii])+'</text><text x="'+(lw-5)+'" y="'+(top+c*cs+cs/2+3.5)+'" text-anchor="end">'+esc(T.S[ii])+'</text>'});
      ord.forEach((ii,r)=>ord.forEach((jj,c)=>{const v=T.SM[ii][jj];s+='<rect class="sm" data-a="'+esc(T.S[ii])+'" data-b="'+esc(T.S[jj])+'" data-v="'+(isFinite(v)?v:'')+'" x="'+(lw+c*cs)+'" y="'+(top+r*cs)+'" width="'+(cs-1)+'" height="'+(cs-1)+'" style="fill:'+heat(v)+'"'+(ii===jj?' stroke="var(--ink)" stroke-width=".8"':'')+'/>';
        if(cs>=30&&isFinite(v))s+='<text x="'+(lw+c*cs+cs/2-.5)+'" y="'+(top+r*cs+cs/2+3.5)+'" text-anchor="middle" style="font-size:9.5px;fill:'+heatInk(v)+';pointer-events:none">'+nf(v,2).replace(/^0,/,',').replace(MINUS+'0,',MINUS+',')+'</text>'}));
      hm='<svg class="ko-sm" viewBox="0 0 '+W+' '+H+'" style="width:100%;max-width:'+W+'px;height:auto" role="img" aria-label="Sektor-Matrix">'+s+'</svg><p class="ko-cap">Diagonale (umrandet) = Ø innerhalb des Sektors.</p>'}
    return '<div class="ko-mut" style="margin-bottom:6px">'+titel+'</div><div class="ko-two"><div>'+tab+'</div><div>'+hm+'</div></div>'}
  function sekt(){const box=$('[data-r=sekt]');let h='';
    if(M&&M.ts.length>=2)h+=sektHTML(sektTab(M.ts,M.C),'Aktuelle Auswahl ('+M.ts.length+' Werte, '+st.tage+' Tage)');
    const k=st.tage;
    if(UNI[k]&&UNI[k].T)h+='<div style="margin-top:16px;padding-top:12px;border-top:1px solid var(--line)">'+sektHTML(UNI[k].T,'Ganzes Universum: '+UNI[k].n+' Aktien, '+k+' Tage')+'</div>';
    else h+='<div class="ko-row" style="margin-top:12px"><button type="button" class="ko-btn" data-act="uni">'+ic('layers')+'Für das ganze Universum berechnen</button><span class="ko-mut" data-r="uprog">lädt alle Aktien-Kursdateien (rund '+U.filter(u=>u.sector!=='ETF'&&u.sector!=='Krypto').length+')</span></div>';
    box.innerHTML=h}
  async function uni(){const k=st.tage,ts=U.filter(u=>u.sector!=='ETF'&&u.sector!=='Krypto').map(u=>u.ticker);
    await loadAll(['SPY'].concat(ts),(d,n)=>{const p=$('[data-r=uprog]');if(p)p.textContent='Lade '+d+' / '+n+' …'});
    const okT=ts.filter(t=>KL.cache[t]&&KL.cache[t].length>2),Gu=grid(okT,k),C=okT.map(()=>new Array(okT.length).fill(NaN));
    const p=$('[data-r=uprog]');if(p)p.textContent='Rechne '+(okT.length*(okT.length-1)/2).toLocaleString('de-DE')+' Paare …';await new Promise(r=>setTimeout(r,20));
    for(let i=0;i<okT.length;i++){C[i][i]=1;for(let j=i+1;j<okT.length;j++){const s=stats(Gu.V[okT[i]],Gu.V[okT[j]]);if(s.n>=MINN)C[i][j]=C[j][i]=s.r}}
    UNI[k]={n:okT.length,T:sektTab(okT,C)};sekt()}

  /* --- Papierdepot --- */
  async function depot(){const box=$('[data-r=pd]'),P=papierOffen();
    if(P.length<1){box.innerHTML='<p class="ko-mut">Keine offenen Positionen im Papierdepot.</p>';return}
    const ts=P.map(p=>p.ticker);box.innerHTML='<p class="ko-prog">Lade Kursdateien …</p>';
    await loadAll(['SPY'].concat(ts));const k=st.tage,okT=ts.filter(t=>KL.cache[t]),Gp=grid(okT.concat(['SPY']),k),C=matrix(okT,Gp).C;
    const wsum=P.reduce((s,p)=>s+(p.wert_ein||0),0)||1,w={};P.forEach(p=>w[p.ticker]=(p.wert_ein||0)/wsum);
    let sum=0,cnt=0,ws=0,wc=0,mx=null;for(let i=0;i<okT.length;i++)for(let j=i+1;j<okT.length;j++){const v=C[i][j];if(!isFinite(v))continue;sum+=v;cnt++;const ww=w[okT[i]]*w[okT[j]];ws+=v*ww;wc+=ww;if(!mx||v>mx.v)mx={a:okT[i],b:okT[j],v}}
    const avg=cnt?sum/cnt:NaN,wavg=wc?ws/wc:NaN,N=okT.length,neff=isFinite(avg)?N/(1+(N-1)*Math.max(0,avg)):NaN;
    const sec={};P.forEach(p=>{const s=(UM[p.ticker]||{}).sector||'–';sec[s]=(sec[s]||0)+w[p.ticker]});const top=Object.entries(sec).sort((a,b)=>b[1]-a[1])[0];
    const beta=t=>{const s=stats(Gp.V.SPY,Gp.V[t]);return s.n>=MINN?s.beta:NaN};
    const warnC=isFinite(avg)&&avg>=.5,warnS=top&&top[1]>=.5&&N>1,warn=warnC||warnS||(mx&&mx.v>=.7);
    const msg=warn?'<div class="ko-warn">'+ic('triangle-alert')+'<div><b>Klumpenrisiko.</b> '+[warnC?'Die Positionen laufen im Schnitt stark gleich (Ø ρ '+nf(avg,2)+').':'',mx&&mx.v>=.7?esc(mx.a)+' und '+esc(mx.b)+' sind fast eine Wette (ρ '+nf(mx.v,2)+').':'',warnS?'Sektor '+esc(top[0])+' macht '+pc(top[1],0)+' des eingesetzten Kapitals aus.':''].filter(Boolean).join(' ')+'</div></div>'
      :'<div class="ko-okb">'+ic('circle-check')+'<div><b>Kein auffälliges Klumpenrisiko</b> nach den Schwellen dieses Moduls: Ø ρ '+nf(avg,2)+' (Schwelle 0,50), höchstes Paar '+(mx?esc(mx.a)+'/'+esc(mx.b)+' '+nf(mx.v,2):'–')+' (Schwelle 0,70), größter Sektor '+(top?esc(top[0])+' '+pc(top[1],0):'–')+' (Schwelle 50 %).</div></div>';
    box.innerHTML=msg+'<div class="ko-kv"><div><span>Offene Positionen</span><b>'+N+'</b></div><div><span>Ø Korrelation (gleich / nach Einsatz)</span><b>'+nf(avg,2)+' / '+nf(wavg,2)+'</b></div><div><span>Effektiv unabhängige Wetten</span><b>'+nf(neff,1)+'</b></div><div><span>Größter Sektor</span><b>'+(top?esc(top[0])+' '+pc(top[1],0):'–')+'</b></div></div>'+
      '<div class="ko-tw"><table class="ko-t"><thead><tr><th>Position</th><th>Sektor</th><th>Einsatz</th><th>Anteil</th><th>Beta zu SPY</th>'+okT.map(t=>'<th>'+esc(t)+'</th>').join('')+'</tr></thead><tbody>'+
      okT.map((t,i)=>{const p=P.find(x=>x.ticker===t);return '<tr><td><a href="#wert/'+encodeURIComponent(t)+'">'+esc(t)+'</a> <span class="ko-mut">'+esc(p.name||'')+'</span></td><td>'+esc((UM[t]||{}).sector||'–')+'</td><td>'+nf(p.wert_ein||0,0)+' €</td><td>'+pc(w[t],0)+'</td><td>'+nf(beta(t),2)+'</td>'+
        okT.map((u,j)=>'<td style="background:'+(i===j?'var(--pan2)':heat(C[i][j]))+';color:'+(i===j?'var(--mut)':heatInk(C[i][j]))+'">'+(i===j?'–':nf(C[i][j],2))+'</td>').join('')+'</tr>'}).join('')+'</tbody></table></div>'+
      '<p class="ko-cap" style="margin-top:8px">Effektiv unabhängige Wetten = N / (1 + (N − 1) · Ø ρ) – Faustformel für gleich gewichtete Positionen. Schwellen (Ø ρ ≥ 0,50, Paar ≥ 0,70, Sektor ≥ 50 %) sind Faustregeln dieses Moduls, keine Desk-Regel. Beta zu SPY bei europäischen Werten wegen der Handelszeiten nur grob. Einsatz = <code>wert_ein</code> in EUR.</p>'+
      '<button type="button" class="ko-btn" data-act="papier">'+ic('layers')+'Positionen in der Matrix zeigen</button>'}

  /* --- Suche --- */
  let sugI=-1,sugL=[];
  function sug(){const q=$('[data-r=q]').value.trim().toUpperCase(),box=$('[data-r=sug]');if(!q){box.style.display='none';return}
    const a=U.filter(u=>!st.sel.includes(u.ticker)),s1=a.filter(u=>u.ticker.toUpperCase().startsWith(q)),s2=a.filter(u=>!s1.includes(u)&&(u.ticker.toUpperCase().includes(q)||String(u.name).toUpperCase().includes(q)));
    sugL=s1.concat(s2).slice(0,8);sugI=sugL.length?0:-1;
    box.innerHTML=sugL.length?sugL.map((u,i)=>'<button type="button" role="option" data-add="'+esc(u.ticker)+'"'+(i===sugI?' class="on"':'')+'><b>'+esc(u.ticker)+'</b><span>'+esc(u.name)+' · '+esc(u.sector)+'</span></button>').join(''):'<button type="button" disabled><span>kein Treffer</span></button>';box.style.display='block'}
  function add(t){if(!t||st.sel.includes(t))return;if(st.sel.length>=MAXSEL){alertMsg('Höchstens '+MAXSEL+' Werte.');return}st.sel.push(t);$('[data-r=q]').value='';$('[data-r=sug]').style.display='none';compute()}
  function alertMsg(m){$('[data-r=chips]').insertAdjacentHTML('beforeend','<span class="ko-mut" style="color:var(--ochre)">'+esc(m)+'</span>')}

  /* --- Ereignisse --- */
  on(el,'input',e=>{if(e.target.dataset.r==='q')sug()});
  on(el,'keydown',e=>{if(e.target.dataset.r!=='q')return;const box=$('[data-r=sug]');
    if(e.key==='ArrowDown'||e.key==='ArrowUp'){if(!sugL.length)return;e.preventDefault();sugI=(sugI+(e.key==='ArrowDown'?1:-1)+sugL.length)%sugL.length;box.querySelectorAll('button').forEach((b,i)=>b.classList.toggle('on',i===sugI))}
    else if(e.key==='Enter'){e.preventDefault();if(sugI>=0&&sugL[sugI])add(sugL[sugI].ticker)}else if(e.key==='Escape'){box.style.display='none'}});
  on(document,'click',e=>{if(!el.contains(e.target)||!e.target.closest('.ko-srch'))$('[data-r=sug]').style.display='none'});
  on(el,'change',e=>{if(e.target.dataset.r==='sek'&&e.target.value){const a=sektorWerte(e.target.value);st.sel=a.slice(0,30);st.paar=null;e.target.value='';compute();
    if(a.length>30)alertMsg('Sektor hat '+a.length+' Werte – die 30 umsatzstärksten gewählt.')}});
  on(el,'click',e=>{const t=e.target.closest('button');if(!t||!el.contains(t))return;
    if(t.dataset.add){add(t.dataset.add);return}
    if(t.dataset.del){st.sel=st.sel.filter(x=>x!==t.dataset.del);compute();return}
    if(t.dataset.tage){st.tage=+t.dataset.tage;compute();depot();return}
    if(t.dataset.ord){st.ord=t.dataset.ord;compute();return}
    const a=t.dataset.act;
    if(a==='papier'){st.sel=papierOffen().map(p=>p.ticker);if(!st.sel.includes('SPY'))st.sel.push('SPY');st.paar=null;compute();el.querySelector('[data-r=hm]').scrollIntoView({block:'nearest',behavior:'smooth'});return}
    if(a==='desk'){st.sel=deskAuswahl();st.paar=null;compute();return}
    if(a==='spy'){add('SPY');return}
    if(a==='leer'){st.sel=[];st.paar=null;compute();return}
    if(a==='tausch'&&st.paar){st.paar=[st.paar[1],st.paar[0]];paar();return}
    if(a==='uni'){t.disabled=true;uni();return}});
  /* Heatmap: Hover + Klick */
  const cellOf=e=>{const r=e.target.closest&&e.target.closest('rect.c');return r&&el.contains(r)?r:null};
  function place(e){tip.style.display='block';const tw=tip.offsetWidth,th=tip.offsetHeight;let x=e.clientX+14,y=e.clientY+14;if(x+tw>innerWidth-8)x=e.clientX-tw-14;if(y+th>innerHeight-8)y=e.clientY-th-14;tip.style.left=Math.max(4,x)+'px';tip.style.top=Math.max(4,y)+'px'}
  on(el,'pointermove',e=>{const c=cellOf(e),hl=el.querySelector('[data-r=hl]');
    const sm=e.target.closest&&e.target.closest('rect.sm');
    if(sm){tip.innerHTML='<b>'+esc(sm.dataset.a)+'</b>'+(sm.dataset.a===sm.dataset.b?' innerhalb':' ↔ <b>'+esc(sm.dataset.b)+'</b>')+'<br>Ø ρ = <b>'+(sm.dataset.v===''?'–':nf(+sm.dataset.v,2))+'</b>';place(e);return}
    const pv=e.target.closest&&e.target.closest('[data-r=psv]');
    if(pv){const box=$('[data-r=paar]'),pts=box._pts||[],bb=pv.getBoundingClientRect(),vb=pv.viewBox.baseVal,k=vb.width/bb.width,x=(e.clientX-bb.left)*k,y=(e.clientY-bb.top)*k;
      let best=null,bd=144*k*k;pv.querySelectorAll('circle[data-k]').forEach(c=>{const dx=c.cx.baseVal.value-x,dy=c.cy.baseVal.value-y,d=dx*dx+dy*dy;if(d<bd){bd=d;best=c}});
      const ph=pv.querySelector('[data-r=phl]');if(best){const p=pts[+best.dataset.k];ph.setAttribute('cx',best.cx.baseVal.value);ph.setAttribute('cy',best.cy.baseVal.value);ph.style.display='';
        tip.innerHTML='<b>'+fd(p[2])+'</b><br>'+esc(st.paar[0])+': '+pc(p[0],2,true)+'<br>'+esc(st.paar[1])+': '+pc(p[1],2,true);place(e)}else{ph.style.display='none';tip.style.display='none'}return}
    if(!c){tip.style.display='none';if(hl)hl.style.display='none';el.querySelectorAll('.ko-lx.on,.ko-ly.on').forEach(x=>x.classList.remove('on'));return}
    const i=+c.dataset.i,j=+c.dataset.j,s=M.S[i][j],a=M.ts[i],b=M.ts[j];
    hl.setAttribute('x',c.getAttribute('x')-.5);hl.setAttribute('y',c.getAttribute('y')-.5);hl.setAttribute('width',HM.cs);hl.setAttribute('height',HM.cs);hl.style.display='';
    el.querySelectorAll('.ko-lx,.ko-ly').forEach(x=>x.classList.toggle('on',(x.dataset.c!=null&&+x.dataset.c===HM.pos[j])||(x.dataset.r2!=null&&+x.dataset.r2===HM.pos[i])));
    tip.innerHTML=i===j?'<b>'+esc(a)+'</b> '+esc((UM[a]||{}).name||''):'<b>'+esc(a)+'</b> ↔ <b>'+esc(b)+'</b><br>ρ = <b>'+nf(M.C[i][j],2)+'</b>'+(s?' · n = '+s.n+' Tage<br>Beta '+esc(b)+' auf '+esc(a)+': '+nf(s.beta,2):'')+(s&&s.n<MINN?'<br><span style="color:var(--ochre)">zu wenige gemeinsame Tage</span>':'');place(e)});
  on(el,'pointerleave',()=>{tip.style.display='none'});
  on(window,'scroll',()=>{tip.style.display='none'},{passive:true});
  on(el,'click',e=>{const c=cellOf(e);if(!c)return;const i=+c.dataset.i,j=+c.dataset.j;if(i===j){location.hash='#wert/'+encodeURIComponent(M.ts[i]);return}
    st.paar=[M.ts[i],M.ts[j]];paar();if(innerWidth<900)$('[data-r=paar]').scrollIntoView({block:'start',behavior:'smooth'})});
  if(window.ResizeObserver){let lw=el.clientWidth;const ro=new ResizeObserver(()=>{const w=el.clientWidth;if(M&&Math.abs(w-lw)>30){lw=w;heatmap();paar()}});ro.observe(el);ac.signal.addEventListener('abort',()=>ro.disconnect())}
  chips();compute();depot();
}

(window.deskMods=window.deskMods||{})['korrelation']={titel:'Korrelation & Sektoren',kurz:'Wie stark laufen Werte gleich? Matrix, Paar-Detail, Sektoren, Klumpenrisiko',icon:'layers',render};
})();
