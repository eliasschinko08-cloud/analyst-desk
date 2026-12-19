/* Analyst-Desk · Modul „Zahlen-Reaktionen“ (19.12.2026)
   Vergangene Zahlentermine je Wert (SEC-8-K-Eingänge aus quant.werte[T].meldungen, ergänzt um quant.reaktionen)
   und die Kursreaktion aus kurse/<T>.json: Lücke zur Eröffnung, 1. Handelstag, 5 Handelstage, jeweils auch gegenüber SPY.
   Übersicht anstehender Termine (quant.termine) mit historischer Ø-Bewegung. Implizite Bewegung aus Optionen gibt es in den
   Daten nicht – deshalb nicht dargestellt. Vorwärtstest, keine Anlageberatung. */
(function(){
'use strict';
const KEY='desk-reaktionen';
const MINUS='\u2212';
const nfc={};
const nf=(v,d)=>{if(v==null||!isFinite(v))return '–';if(Math.abs(v)<0.5*Math.pow(10,-d))v=0;if(!nfc[d])nfc[d]=new Intl.NumberFormat('de-DE',{minimumFractionDigits:d,maximumFractionDigits:d});return nfc[d].format(v).replace('-',MINUS)};
const pc=(v,d=1,sg=true)=>v==null||!isFinite(v)?'–':(sg&&v>0?'+':'')+nf(v*100,d)+' %';
const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const ic=n=>'<svg class="ic" aria-hidden="true"><use href="#i-'+n+'"/></svg>';
const WT=['So','Mo','Di','Mi','Do','Fr','Sa'];
const fd=d=>d?d.slice(8,10)+'.'+d.slice(5,7)+'.'+d.slice(0,4):'–';
const fds=d=>d?d.slice(8,10)+'.'+d.slice(5,7)+'.':'–';
const wt=d=>WT[new Date(d+'T12:00:00Z').getUTCDay()];
const cls=v=>v==null||!isFinite(v)?'zr-na':v>0?'zr-up':v<0?'zr-dn':'';

/* ---------- Kursdateien: gemeinsamer Lader (max. 6 parallel, Zwischenspeicher) ---------- */
const KL=window.deskKurseLader||(window.deskKurseLader=(function(){const C={},P={},Q=[];let act=0;
  function pump(){while(act<6&&Q.length){const [t,res]=Q.shift();act++;
    fetch('kurse/'+encodeURIComponent(t)+'.json').then(r=>r.ok?r.json():null).catch(()=>null).then(k=>{act--;C[t]=Array.isArray(k)?k:null;res(C[t]);pump()})}}
  return {get(t){if(t in C)return Promise.resolve(C[t]);if(P[t])return P[t];return P[t]=new Promise(res=>{Q.push([t,res]);pump()})},cache:C}})());

/* ---------- Handelszeiten (Zuordnung Meldung → Reaktionstag) ---------- */
let UM={};
function sess(t){const u=UM[t]||{};if(u.markt==='US'||u.markt==='US-ETF'||!/\./.test(t))return {tz:'America/New_York',o:570,c:960,us:true,z:'ET'};
  if(/\.L$/.test(t))return {tz:'Europe/London',o:480,c:990,us:false,z:'London'};return {tz:'Europe/Berlin',o:540,c:1050,us:false,z:'MEZ'}}
const dtf={};
function local(iso,tz){if(!dtf[tz])dtf[tz]=new Intl.DateTimeFormat('en-CA',{timeZone:tz,year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'});
  const p={};dtf[tz].formatToParts(new Date(iso)).forEach(x=>p[x.type]=x.value);return {d:p.year+'-'+p.month+'-'+p.day,hm:(+p.hour)*60+(+p.minute),hh:p.hour+':'+p.minute}}

/* ---------- Ereignisse ---------- */
let RX={},PM={};
function events(t){const W=(((window.D||{}).quant||{}).werte||{})[t]||{},m=new Map();
  (W.meldungen||[]).forEach(x=>{if(x.accepted_utc)m.set(x.accepted_utc,{utc:x.accepted_utc,url:x.url})});
  (RX[t]||[]).forEach(x=>{if(x.meldung_utc&&!m.has(x.meldung_utc))m.set(x.meldung_utc,{utc:x.meldung_utc,url:x.url})});
  return [...m.values()].sort((a,b)=>a.utc<b.utc?-1:1)}
function react(t,k,spy){/* je Ereignis: Reaktionstag = erster Handelstag mit Schluss nach der Meldung */
  const S=sess(t),ev=events(t),out=[];if(!k)return out;const dates=k.map(r=>r[0]);
  const sp=new Map();(spy||[]).forEach(r=>sp.set(r[0],r[1]));const spyAt=d=>{if(sp.has(d))return sp.get(d);let best=null;for(const r of spy||[]){if(r[0]<=d)best=r[1];else break}return best};
  ev.forEach(e=>{const L=local(e.utc,S.tz);let i0=-1;
    for(let i=0;i<dates.length;i++){if(L.hm>=S.c?dates[i]>L.d:dates[i]>=L.d){i0=i;break}}
    const o={utc:e.utc,url:e.url,lok:L,zeit:L.hm<S.o?'vor Börse':L.hm>=S.c?'nach Börse':'während Handel',unsicher:!S.us,S};
    if(i0<1){o.fehlt=i0<0?'Reaktionstag noch nicht in den Kursen':'kein Vortagesschluss in den Kursen';out.push(o);return}
    const lag=(new Date(dates[i0]+'T00:00:00Z')-new Date(L.d+'T00:00:00Z'))/864e5;if(lag>6){o.fehlt='Kurslücke um den Termin';out.push(o);return}
    const pre=k[i0-1][1],t0=k[i0];o.tag=t0[0];o.vortag=k[i0-1][0];o.r1=t0[1]/pre-1;o.gap=t0[4]>0?t0[4]/pre-1:null;o.r5=k[i0+4]?k[i0+4][1]/pre-1:null;o.d5=k[i0+4]?k[i0+4][0]:null;
    const s0=spyAt(o.vortag),s1=spyAt(o.tag),s5=o.d5?spyAt(o.d5):null;o.s1=s0&&s1?s1/s0-1:null;o.s5=s0&&s5?s5/s0-1:null;
    o.x1=o.s1!=null?o.r1-o.s1:null;o.x5=o.r5!=null&&o.s5!=null?o.r5-o.s5:null;
    o.pfad=[];for(let j=-5;j<=10;j++){const r=k[i0+j];if(!r){o.pfad.push(null);continue}const v=r[1]/pre-1,sv=spyAt(r[0]);o.pfad.push({j,d:r[0],v,x:s0&&sv?v-(sv/s0-1):null})}
    const rx=(RX[t]||[]).find(x=>x.meldung_utc===e.utc);o.vol=rx&&rx.vol_faktor!=null?rx.vol_faktor:null;
    const pm=(PM[t]||[]).find(x=>x.accepted_utc===e.utc);if(pm)o.pm=pm;
    out.push(o)});
  return out}
function agg(E,rel){const a=E.filter(e=>(rel?e.x1:e.r1)!=null),v=a.map(e=>rel?e.x1:e.r1),n=v.length;if(!n)return {n:0};
  const m=v.reduce((s,x)=>s+x,0)/n,abs=v.reduce((s,x)=>s+Math.abs(x),0)/n,sd=n>1?Math.sqrt(v.reduce((s,x)=>s+(x-m)*(x-m),0)/(n-1)):null,pos=v.filter(x=>x>0).length/n;
  const v5=E.map(e=>rel?e.x5:e.r5).filter(x=>x!=null),g=E.map(e=>e.gap).filter(x=>x!=null);
  const mx=a.reduce((b,e)=>Math.abs(rel?e.x1:e.r1)>Math.abs(b?(rel?b.x1:b.r1):0)?e:b,null);
  return {n,m,abs,sd,pos,m5:v5.length?v5.reduce((s,x)=>s+x,0)/v5.length:null,n5:v5.length,gap:g.length?g.reduce((s,x)=>s+x,0)/g.length:null,mx,letzte:a[a.length-1]}}

/* ---------- CSS ---------- */
const CSS=`
.zr{display:grid;gap:14px;color:var(--ink);font-size:14px;min-width:0}
.zr *{box-sizing:border-box}
.zr-pan{background:var(--pan);border:1px solid var(--line);border-radius:var(--r);padding:14px 16px;min-width:0}
.zr-hd{display:flex;align-items:baseline;gap:8px 14px;flex-wrap:wrap;margin:0 0 10px}
.zr-hd h3{font:650 16px/1.25 var(--fd,inherit);margin:0;letter-spacing:-.01em}
.zr-hd h3 a{color:inherit;text-decoration:none}
.zr-hd h3 a:hover{text-decoration:underline}
.zr-mut{color:var(--mut);font-size:12.5px}
.zr-row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.zr-btn{font:inherit;font-size:13px;line-height:1.3;color:var(--ink);background:var(--pan);border:1px solid var(--line);border-radius:var(--r2);padding:5px 10px;cursor:pointer;display:inline-flex;align-items:center;gap:6px}
.zr-btn:hover{border-color:var(--acc)}
.zr-btn .ic{width:15px;height:15px}
.zr-btn:focus-visible,.zr input:focus-visible,.zr tr:focus-visible{outline:2px solid var(--acc);outline-offset:1px}
.zr-seg{display:inline-flex;border:1px solid var(--line);border-radius:var(--r2);overflow:hidden}
.zr-seg button{font:inherit;font-size:13px;background:var(--pan);color:var(--mut);border:0;border-left:1px solid var(--line);padding:5px 10px;cursor:pointer}
.zr-seg button:first-child{border-left:0}
.zr-seg button[aria-pressed=true]{background:color-mix(in srgb,var(--acc) 12%,var(--pan));color:var(--ink);font-weight:600}
.zr-srch{position:relative;flex:0 1 260px}
.zr-srch input{width:100%;font:inherit;font-size:13.5px;color:var(--ink);background:var(--pan);border:1px solid var(--line);border-radius:var(--r2);padding:6px 9px}
.zr-sug{position:absolute;left:0;right:0;top:calc(100% + 3px);z-index:30;background:var(--pan);border:1px solid var(--line);border-radius:var(--r2);max-height:280px;overflow:auto;display:none}
.zr-sug button{display:flex;width:100%;gap:8px;align-items:baseline;text-align:left;font:inherit;font-size:13px;background:none;border:0;border-bottom:1px solid var(--line);color:var(--ink);padding:6px 9px;cursor:pointer}
.zr-sug button:last-child{border-bottom:0}
.zr-sug button:hover,.zr-sug button.on{background:var(--pan2)}
.zr-sug b{min-width:64px}
.zr-sug span{color:var(--mut);font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.zr-tw{overflow-x:auto;-webkit-overflow-scrolling:touch;border:1px solid var(--line);border-radius:var(--r2)}
.zr-tw.zr-max{max-height:560px;overflow-y:auto}
table.zr-t{width:100%;border-collapse:separate;border-spacing:0;font-size:13px}
.zr-t th{position:sticky;top:0;z-index:1;background:var(--pan2);text-align:right;font-weight:600;font-size:12px;color:var(--mut);padding:7px 9px;border-bottom:1px solid var(--line);white-space:nowrap}
.zr-t th[data-s]{cursor:pointer;user-select:none}
.zr-t th[data-s]:hover,.zr-t th[aria-sort]{color:var(--ink)}
.zr-t th .ic{width:12px;height:12px;vertical-align:-1px;margin-left:2px}
.zr-t td{padding:6px 9px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.zr-t th:first-child,.zr-t td:first-child{text-align:left;position:sticky;left:0;background:var(--pan)}
.zr-t th:first-child{z-index:2;background:var(--pan2)}
.zr-t .zr-l{text-align:left}
.zr-t tr:last-child td{border-bottom:0}
.zr-t tbody tr[data-t]{cursor:pointer}
.zr-t tbody tr:hover td{background:var(--pan2)}
.zr-t tbody tr.on td{background:color-mix(in srgb,var(--acc) 9%,var(--pan))}
.zr-t a{color:var(--ink);font-weight:650;text-decoration:none}
.zr-t a:hover{text-decoration:underline}
.zr-t .zr-nm{color:var(--mut);font-weight:400;margin-left:6px;font-size:12px}
.zr-up{color:var(--moss)}.zr-dn{color:var(--brick)}.zr-na{color:var(--mut)}
.zr-bar{display:inline-block;height:7px;border-radius:2px;background:var(--acc);vertical-align:middle;margin-right:6px;opacity:.75}
.zr-kv{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:1px;background:var(--line);border:1px solid var(--line);border-radius:var(--r2);overflow:hidden;margin:4px 0 14px}
.zr-kv div{background:var(--pan);padding:8px 10px;min-width:0}
.zr-kv span{display:block;font-size:11.5px;color:var(--mut)}
.zr-kv b{font:650 18px/1.25 var(--fd,inherit);font-variant-numeric:tabular-nums}
.zr-kv small{display:block;font-size:11.5px;color:var(--mut)}
.zr-two{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:16px;margin-bottom:12px}
.zr-cap{font-size:12px;color:var(--mut);margin:0 0 4px}
.zr-sv{display:block;width:100%;height:auto}
.zr-sv text{font-size:10.5px;fill:var(--mut);font-family:inherit}
.zr-tip{position:fixed;z-index:60;pointer-events:none;background:var(--pan);color:var(--ink);border:1px solid var(--line);border-radius:var(--r2);padding:7px 9px;font-size:12.5px;line-height:1.45;max-width:290px;display:none}
.zr-note{font-size:12px;color:var(--mut);margin:0;line-height:1.5}
.zr-empty{padding:16px 0;color:var(--mut);font-size:13.5px}
.zr-flag{color:var(--ochre)}
@media (max-width:980px){.zr-kv{grid-template-columns:repeat(3,minmax(0,1fr))}.zr-two{grid-template-columns:1fr}}
@media (max-width:640px){.zr-pan{padding:12px 11px}.zr-t .zr-o,.zr-t .zr-nm{display:none}.zr-t td,.zr-t th{padding:6px 7px}.zr-kv{grid-template-columns:repeat(2,minmax(0,1fr))}.zr-srch{flex:1 1 100%}}
`;
function css(){if(!document.getElementById('mod-reaktionen-css')){const s=document.createElement('style');s.id='mod-reaktionen-css';s.textContent=CSS;document.head.appendChild(s)}}

/* ---------- Zustand ---------- */
let st=null;
function load(){let x=null;try{x=JSON.parse(localStorage.getItem(KEY)||'null')}catch(e){}
  const s={fen:30,modus:'kommend',sort:{k:'datum',d:1},t:null,rel:false};
  if(x){if([14,30,60,90].includes(x.fen))s.fen=x.fen;if(['kommend','alle'].includes(x.modus))s.modus=x.modus;if(x.sort&&x.sort.k)s.sort=x.sort;if(x.t&&UM[x.t])s.t=x.t;s.rel=!!x.rel}return s}
function save(){try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}}

function render(el){
  if(!window.D||!window.D.universe){el.innerHTML='<p class="zr-note">Daten werden geladen …</p>';window.addEventListener('desk-data',()=>render(el),{once:true});return}
  css();const D=window.D,q=D.quant||{};
  UM={};(D.universe||[]).forEach(u=>UM[u.ticker]=u);RX={};(q.reaktionen||[]).forEach(r=>(RX[r.ticker]=RX[r.ticker]||[]).push(r));
  PM={};Object.entries(q.werte||{}).forEach(([t,w])=>{if(w.pm)PM[t]=w.pm});
  const TE=q.termine||{},MIT=Object.keys(UM).filter(t=>events(t).length);
  st=load();{const a=window.deskWzArg;if(a&&a.mod==='reaktionen'&&a.tk){window.deskWzArg=null;if(MIT.includes(a.tk)){st.t=a.tk;st.modus='alle'}}}if(!st.t){const up=Object.entries(TE).filter(([t,v])=>MIT.includes(t)&&v.datum).sort((a,b)=>a[1].datum<b[1].datum?-1:1);st.t=up.length?up[0][0]:MIT[0]||null}
  if(el._zr)el._zr.abort();const ac=new AbortController();el._zr=ac;const on=(t,ev,f,o)=>t.addEventListener(ev,f,Object.assign({signal:ac.signal},o||{}));
  const today=new Date();today.setHours(0,0,0,0);const iso=d=>d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
  const heute=iso(today),tage=d=>Math.round((new Date(d+'T00:00:00')-today)/864e5);
  const EVC={};/* Ereignis-Cache je Ticker */
  const evOf=t=>EVC[t]||(KL.cache[t]!==undefined&&KL.cache.SPY!==undefined?(EVC[t]=react(t,KL.cache[t],KL.cache.SPY)):null);

  el.innerHTML='<div class="zr">'+
    '<div class="zr-pan"><div class="zr-hd"><h3>Übersicht</h3><span class="zr-mut" data-r="osub"></span></div>'+
      '<div class="zr-row" style="margin-bottom:10px"><div class="zr-seg" data-r="modus"><button type="button" data-modus="kommend">Anstehende Zahlen</button><button type="button" data-modus="alle">Alle Werte mit Historie</button></div>'+
      '<div class="zr-seg" data-r="fen">'+[14,30,60,90].map(f=>'<button type="button" data-fen="'+f+'">'+f+' Tage</button>').join('')+'</div></div>'+
      '<div data-r="ov"></div></div>'+
    '<div class="zr-pan" data-r="det"></div>'+
    '<p class="zr-note">Quellen: Meldezeitpunkte = SEC-Eingang der Ergebnis-8-K (<code>quant.werte[T].meldungen</code>, ergänzt um <code>quant.reaktionen</code>); Kurse = Yahoo-Tagesschluss (<code>kurse/&lt;T&gt;.json</code>, rund ein Jahr); anstehende Termine = <code>quant.termine</code> mit Quelle und Status. '+
      'Reaktionstag = erster Handelstag, dessen Schluss nach der Meldung liegt (Meldung nach Börsenschluss → nächster Tag). 1. Tag = Schluss Reaktionstag ÷ Schluss Vortag − 1; 5 Tage = Schluss 4 Handelstage später ÷ Schluss Vortag − 1; Lücke = Eröffnung ÷ Schluss Vortag − 1; „ggü. SPY“ zieht die SPY-Rendite im selben Zeitraum ab. '+
      'Bei Werten außerhalb der USA ist der SEC-Eingang oft später als die eigentliche Veröffentlichung – solche Termine sind markiert. Implizite Bewegung aus Optionspreisen liegt in den Daten nicht vor und wird nicht gezeigt. Vergangene Reaktionen sind keine Prognose.</p>'+
    '<div class="zr-tip" data-r="tip"></div></div>';
  const $=s=>el.querySelector(s),tip=$('[data-r=tip]');
  function place(e){tip.style.display='block';const tw=tip.offsetWidth,th=tip.offsetHeight;let x=e.clientX+14,y=e.clientY+14;if(x+tw>innerWidth-8)x=e.clientX-tw-14;if(y+th>innerHeight-8)y=e.clientY-th-14;tip.style.left=Math.max(4,x)+'px';tip.style.top=Math.max(4,y)+'px'}

  /* --- Übersicht --- */
  function ovRows(){let ts;
    if(st.modus==='kommend'){const bis=iso(new Date(today.getTime()+st.fen*864e5));ts=Object.keys(TE).filter(t=>UM[t]&&TE[t].datum&&TE[t].datum>=heute&&TE[t].datum<=bis)}
    else ts=MIT.slice();
    return ts.map(t=>{const E=evOf(t),a=E?agg(E,st.rel):null,te=TE[t]||{};
      return {t,n:(UM[t]||{}).name||t,datum:te.datum||'',zeit:te.zeit||'',quelle:te.quelle||'',eps:te.eps_konsens,in:te.datum?tage(te.datum):null,hist:events(t).length,
        geladen:!!E,k:a&&a.n?a.n:0,abs:a&&a.n?a.abs:null,m:a&&a.n?a.m:null,pos:a&&a.n?a.pos:null,sd:a&&a.n?a.sd:null,m5:a&&a.n?a.m5:null,last:a&&a.letzte?(st.rel?a.letzte.x1:a.letzte.r1):null}})}
  function quelleKurz(q){return /bestätigt/.test(q)?'bestätigt':/geschätzt/.test(q)?'geschätzt':/sekundär|Finnhub/.test(q)?'sekundär':q||'–'}
  let ovPending=false;
  function ov(){const R=ovRows(),box=$('[data-r=ov]');
    el.querySelectorAll('[data-modus]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.modus===st.modus)));
    el.querySelectorAll('[data-fen]').forEach(b=>{b.setAttribute('aria-pressed',String(+b.dataset.fen===st.fen));b.disabled=st.modus!=='kommend';b.style.opacity=st.modus==='kommend'?'':'.45'});
    /* fehlende Kurse nachladen */
    const need=R.filter(r=>!r.geladen&&r.hist).map(r=>r.t);if(need.length&&!ovPending){ovPending=true;let c=0;const tick=()=>{c++;if(c%6===0||c===need.length+1)ov()};
      KL.get('SPY').then(()=>Promise.all(need.map(t=>KL.get(t).then(tick)))).then(()=>{ovPending=false;ov()})}
    const loaded=R.filter(r=>r.geladen||!r.hist).length;
    $('[data-r=osub]').textContent=(st.modus==='kommend'?R.length+' Termine vom '+fds(heute)+' bis '+fds(iso(new Date(today.getTime()+st.fen*864e5))):R.length+' Werte mit Zahlenterminen in den Daten')+(loaded<R.length?' · Kurse '+loaded+' / '+R.length+' …':'')+(st.rel?' · Reaktionen ggü. SPY':'');
    if(!R.length){const nx=Object.entries(TE).filter(([t,v])=>UM[t]&&v.datum&&v.datum>=heute).sort((a,b)=>a[1].datum<b[1].datum?-1:1).slice(0,3);
      box.innerHTML='<div class="zr-empty">Keine Zahlentermine in den nächsten '+st.fen+' Tagen in den Daten.'+(nx.length?' Nächste Termine: '+nx.map(([t,v])=>'<b>'+esc(t)+'</b> '+wt(v.datum)+' '+fd(v.datum)).join(', ')+'.':'')+
        ' <button type="button" class="zr-btn" data-fen="'+(st.fen<30?30:st.fen<60?60:90)+'" style="margin-left:6px">auf '+(st.fen<30?30:st.fen<60?60:90)+' Tage erweitern</button></div>';return}
    const sk=st.sort.k,sd=st.sort.d,key=r=>r[sk];
    R.sort((a,b)=>{const x=key(a),y=key(b);if((x==null||x==='')&&(y==null||y===''))return a.t<b.t?-1:1;if(x==null||x==='')return 1;if(y==null||y==='')return -1;return (typeof x==='string'?x.localeCompare(y,'de'):x-y)*sd||(a.t<b.t?-1:1)});
    const mxAbs=Math.max(.01,...R.map(r=>r.abs||0));
    const th=(k,l,cl)=>'<th data-s="'+k+'"'+(cl?' class="'+cl+'"':'')+(sk===k?' aria-sort="'+(sd<0?'descending':'ascending')+'"':'')+'>'+l+(sk===k?ic(sd<0?'arrow-down':'arrow-up'):'')+'</th>';
    const kom=st.modus==='kommend';
    box.innerHTML='<div class="zr-tw zr-max"><table class="zr-t"><thead><tr>'+th('t','Wert')+(kom?th('datum','Termin','zr-l')+th('zeit','Zeit','zr-l zr-o')+th('quelle','Status','zr-l zr-o'):th('datum','nächster Termin','zr-l'))+
      th('k','Termine','zr-o')+th('abs','Ø Betrag 1. Tag')+th('m','Ø 1. Tag')+th('pos','positiv','zr-o')+th('sd','Streuung','zr-o')+th('m5','Ø 5 Tage','zr-o')+th('last','zuletzt','zr-o')+(kom?th('eps','EPS-Konsens','zr-o'):'')+'</tr></thead><tbody>'+
      R.map(r=>'<tr data-t="'+esc(r.t)+'" tabindex="0"'+(r.t===st.t?' class="on"':'')+'><td><a href="#wert/'+encodeURIComponent(r.t)+'">'+esc(r.t)+'</a><span class="zr-nm">'+esc(String(r.n).slice(0,22))+'</span></td>'+
        (kom?'<td class="zr-l">'+wt(r.datum)+' '+fds(r.datum)+' <span class="zr-mut">in '+r.in+' T</span></td><td class="zr-l zr-o">'+esc(r.zeit||'–')+'</td><td class="zr-l zr-o" title="'+esc(r.quelle)+'">'+esc(quelleKurz(r.quelle))+'</td>':'<td class="zr-l">'+(r.datum?wt(r.datum)+' '+fd(r.datum):'–')+'</td>')+
        '<td class="zr-o">'+(r.hist?r.k||(r.geladen?0:'…'):'<span class="zr-na">keine</span>')+'</td>'+
        '<td>'+(r.abs!=null?'<span class="zr-bar" style="width:'+Math.round(r.abs/mxAbs*48)+'px"></span>'+pc(r.abs,1,false):'<span class="zr-na">–</span>')+'</td>'+
        '<td class="'+cls(r.m)+'">'+pc(r.m)+'</td><td class="zr-o">'+(r.pos!=null?nf(r.pos*100,0)+' %':'<span class="zr-na">–</span>')+'</td><td class="zr-o">'+(r.sd!=null?pc(r.sd,1,false):'<span class="zr-na">–</span>')+'</td>'+
        '<td class="zr-o '+cls(r.m5)+'">'+pc(r.m5)+'</td><td class="zr-o '+cls(r.last)+'">'+pc(r.last)+'</td>'+(kom?'<td class="zr-o">'+(r.eps!=null?nf(r.eps,2):'<span class="zr-na">–</span>')+'</td>':'')+'</tr>').join('')+
      '</tbody></table></div><p class="zr-cap" style="margin-top:6px">Zeile anklicken öffnet das Detail. „Termine“ = vergangene Zahlentermine mit Kursen (höchstens rund ein Jahr). Werte ohne SEC-8-K (meist Europa) haben keine Historie.</p>'}

  /* --- Detail --- */
  let hiE=-1;
  async function det(){const box=$('[data-r=det]'),t=st.t;save();
    const head='<div class="zr-hd"><h3>'+(t?'<a href="#wert/'+encodeURIComponent(t)+'">'+esc(t)+'</a> <span class="zr-mut" style="font-size:14px;font-weight:400">'+esc((UM[t]||{}).name||'')+' · '+esc((UM[t]||{}).sector||'')+'</span>':'Detail')+'</h3></div>'+
      '<div class="zr-row" style="margin-bottom:10px"><div class="zr-srch"><input type="search" data-r="q" placeholder="Anderen Wert wählen …" autocomplete="off" aria-label="Wert wählen"><div class="zr-sug" data-r="sug"></div></div>'+
      '<div class="zr-seg"><button type="button" data-rel="0" aria-pressed="'+(!st.rel)+'">absolut</button><button type="button" data-rel="1" aria-pressed="'+st.rel+'">ggü. SPY</button></div></div>';
    if(!t){box.innerHTML=head+'<p class="zr-empty">Kein Wert gewählt.</p>';return}
    if(!events(t).length){box.innerHTML=head+naechster(t)+'<p class="zr-empty">Für '+esc(t)+' liegen keine vergangenen Zahlentermine in den Daten (SEC-8-K gibt es nur für US-Meldepflichtige; europäische Termine sind nur als nächster Termin hinterlegt).</p>';return}
    box.innerHTML=head+'<p class="zr-empty">Lade Kurse …</p>';
    await Promise.all([KL.get(t),KL.get('SPY')]);if(st.t!==t)return;
    const E=evOf(t)||[],a=agg(E,st.rel),ok=E.filter(e=>e.r1!=null);
    if(!ok.length){box.innerHTML=head+naechster(t)+'<p class="zr-empty">Zahlentermine vorhanden, aber keine passenden Kurse: '+E.map(e=>esc(fd(e.lok.d))+' ('+esc(e.fehlt||'')+')').join(', ')+'.</p>';return}
    const V=e=>st.rel?e.x1:e.r1,V5=e=>st.rel?e.x5:e.r5;
    const kv='<div class="zr-kv"><div><span>Ø Betrag 1. Tag</span><b>'+pc(a.abs,1,false)+'</b><small>typische Bewegung</small></div>'+
      '<div><span>Ø 1. Tag</span><b class="'+cls(a.m)+'">'+pc(a.m)+'</b><small>mit Vorzeichen</small></div>'+
      '<div><span>Streuung</span><b>'+(a.sd!=null?pc(a.sd,1,false):'–')+'</b><small>Std.-Abw., n = '+a.n+'</small></div>'+
      '<div><span>Anteil positiv</span><b>'+nf(a.pos*100,0)+' %</b><small>'+Math.round(a.pos*a.n)+' von '+a.n+'</small></div>'+
      '<div><span>Ø 5 Tage</span><b class="'+cls(a.m5)+'">'+pc(a.m5)+'</b><small>'+(a.n5<a.n?a.n5+' von '+a.n+' abgeschlossen':'inkl. Reaktionstag')+'</small></div>'+
      '<div><span>Größte Reaktion</span><b class="'+cls(a.mx?V(a.mx):null)+'">'+pc(a.mx?V(a.mx):null)+'</b><small>'+(a.mx?fd(a.mx.tag):'')+'</small></div></div>';
    box.innerHTML=head+naechster(t,a)+kv+'<div class="zr-two"><div><p class="zr-cap">Reaktion je Termin: voll = 1. Tag, Rahmen = 5 Tage'+(st.rel?' (ggü. SPY)':'')+', gestrichelt = Ø 1. Tag</p><div data-r="bars"></div></div>'+
      '<div><p class="zr-cap">Ereignisfenster: Kurs ab Vortagesschluss (= 0), 5 Tage vor bis 10 Tage nach der Reaktion'+(st.rel?', ggü. SPY':'')+'. Dick = Durchschnitt.</p><div data-r="path"></div></div></div>'+
      '<div data-r="tab"></div>';
    const draw=()=>{bars(E,a);pfad(E);tab(E)};draw();box._draw=draw}
  function naechster(t,a){const te=TE[t];if(!te||!te.datum)return '<p class="zr-mut" style="margin:0 0 10px">Kein nächster Termin in den Daten.</p>';
    const n=tage(te.datum);return '<p style="margin:0 0 10px;font-size:13.5px">'+ic('calendar-days')+' Nächste Zahlen <b>'+wt(te.datum)+' '+fd(te.datum)+'</b>'+(n>=0?' (in '+n+' Tagen)':' <span class="zr-flag">(Datum liegt zurück – Termin prüfen)</span>')+
      (te.zeit?' · '+esc(te.zeit):'')+' · <span class="zr-mut">'+esc(te.quelle||'')+'</span>'+(te.eps_konsens!=null?' · EPS-Konsens '+nf(te.eps_konsens,2):'')+
      (a&&a.n?' · historisch Ø ±'+nf(a.abs*100,1)+' % am 1. Tag':'')+'</p>'}
  function bars(E,a){const box=$('[data-r=bars]'),ev=E.filter(e=>e.r1!=null),V=e=>st.rel?e.x1:e.r1,V5=e=>st.rel?e.x5:e.r5;
    const W=Math.max(280,Math.min(560,box.clientWidth||480)),H=210,L=40,R=6,T=10,B=34;
    const vals=ev.flatMap(e=>[V(e),V5(e)]).filter(x=>x!=null),mx=Math.max(.02,...vals.map(Math.abs))*1.12;
    const Y=v=>T+(1-(v+mx)/(2*mx))*(H-T-B),bw=(W-L-R)/ev.length,w=Math.min(26,bw*.32);
    const stp=mx>.3?.1:mx>.15?.05:mx>.06?.02:.01;let g='';for(let v=-Math.floor(mx/stp)*stp;v<=mx+1e-9;v+=stp){const y=Y(v);g+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+y.toFixed(1)+'" y2="'+y.toFixed(1)+'" stroke="var(--line)"'+(Math.abs(v)<1e-9?' stroke-width="1.5" stroke="var(--mut)"':'')+'/><text x="'+(L-5)+'" y="'+(y+3.5).toFixed(1)+'" text-anchor="end">'+pc(Math.abs(v)<1e-9?0:v,0)+'</text>'}
    if(a.n&&a.m!=null)g+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+Y(a.m).toFixed(1)+'" y2="'+Y(a.m).toFixed(1)+'" stroke="var(--ink)" stroke-dasharray="5 4" stroke-opacity=".7"/>';
    ev.forEach((e,i)=>{const cx=L+bw*i+bw/2,v=V(e),v5=V5(e),col=v>=0?'var(--moss)':'var(--brick)',c5=v5!=null&&v5>=0?'var(--moss)':'var(--brick)';
      g+='<g data-e="'+E.indexOf(e)+'" style="cursor:pointer"><rect x="'+(cx-bw/2)+'" y="'+T+'" width="'+bw+'" height="'+(H-T-B)+'" fill="transparent"/>'+
        '<rect x="'+(cx-w-1).toFixed(1)+'" y="'+Math.min(Y(v),Y(0)).toFixed(1)+'" width="'+w.toFixed(1)+'" height="'+Math.max(1,Math.abs(Y(v)-Y(0))).toFixed(1)+'" fill="'+col+'" rx="2"/>'+
        (v5!=null?'<rect x="'+(cx+1).toFixed(1)+'" y="'+Math.min(Y(v5),Y(0)).toFixed(1)+'" width="'+w.toFixed(1)+'" height="'+Math.max(1,Math.abs(Y(v5)-Y(0))).toFixed(1)+'" fill="'+c5+'" fill-opacity=".12" stroke="'+c5+'" stroke-width="1.3" rx="2"/>':'')+
        '<text x="'+cx.toFixed(1)+'" y="'+(H-B+14)+'" text-anchor="middle" style="fill:var(--ink)">'+fds(e.tag)+(e.tag.slice(2,4)!==new Date().getFullYear().toString().slice(2)?e.tag.slice(2,4):'')+'</text>'+
        '<text x="'+cx.toFixed(1)+'" y="'+(H-B+27)+'" text-anchor="middle">'+pc(v,1)+'</text></g>'});
    box.innerHTML='<svg class="zr-sv" data-r="bsv" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Reaktionen je Termin">'+g+'</svg>';box._ev=E}
  function pfad(E){const box=$('[data-r=path]'),ev=E.filter(e=>e.pfad&&e.r1!=null),K=st.rel?'x':'v';
    const W=Math.max(280,Math.min(560,box.clientWidth||480)),H=210,L=40,R=16,T=10,B=24,X=j=>L+(j+5)/15*(W-L-R);
    const all=ev.flatMap(e=>e.pfad.filter(p=>p&&p[K]!=null).map(p=>p[K])),mx=Math.max(.02,...all.map(Math.abs))*1.08,Y=v=>T+(1-(v+mx)/(2*mx))*(H-T-B);
    const stp=mx>.3?.1:mx>.15?.05:mx>.06?.02:.01;let g='';for(let v=-Math.floor(mx/stp)*stp;v<=mx+1e-9;v+=stp){const y=Y(v);g+='<line x1="'+L+'" x2="'+(W-R)+'" y1="'+y.toFixed(1)+'" y2="'+y.toFixed(1)+'" stroke="var(--line)"'+(Math.abs(v)<1e-9?' stroke="var(--mut)" stroke-width="1.5"':'')+'/><text x="'+(L-5)+'" y="'+(y+3.5).toFixed(1)+'" text-anchor="end">'+pc(Math.abs(v)<1e-9?0:v,0)+'</text>'}
    [-5,0,5,10].forEach(j=>{g+='<text x="'+X(j).toFixed(1)+'" y="'+(H-6)+'" text-anchor="middle">'+(j===0?'Reaktion':j>0?'+'+j:j)+'</text>'});
    g+='<line x1="'+X(0)+'" x2="'+X(0)+'" y1="'+T+'" y2="'+(H-B)+'" stroke="var(--mut)" stroke-dasharray="3 3"/>';
    const line=(pts,attr)=>'<polyline fill="none" points="'+pts.map(p=>X(p[0]).toFixed(1)+','+Y(p[1]).toFixed(1)).join(' ')+'" '+attr+'/>';
    ev.forEach(e=>{const pts=e.pfad.filter(p=>p&&p[K]!=null).map(p=>[p.j,p[K]]),i=E.indexOf(e),col=e.r1>=0?'var(--moss)':'var(--brick)';
      g+='<g data-e="'+i+'">'+line(pts,'stroke="'+col+'" stroke-opacity="'+(hiE===i?1:.45)+'" stroke-width="'+(hiE===i?2.6:1.4)+'"')+line(pts,'stroke="transparent" stroke-width="10" style="cursor:pointer"')+'</g>'});
    const mean=[];for(let j=-5;j<=10;j++){const v=ev.map(e=>e.pfad[j+5]).filter(p=>p&&p[K]!=null).map(p=>p[K]);if(v.length)mean.push([j,v.reduce((s,x)=>s+x,0)/v.length])}
    if(mean.length>1)g+=line(mean,'stroke="var(--ink)" stroke-width="2.6" style="pointer-events:none"');
    box.innerHTML='<svg class="zr-sv" data-r="psv" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Ereignisfenster">'+g+'</svg>'}
  function tab(E){const box=$('[data-r=tab]'),hasPm=E.some(e=>e.pm),hasVol=E.some(e=>e.vol!=null);
    box.innerHTML='<div class="zr-tw"><table class="zr-t"><thead><tr><th>Meldung (SEC-Eingang)</th><th class="zr-l zr-o">Zeitpunkt</th><th class="zr-l zr-o">Reaktionstag</th><th>Lücke</th><th>1. Tag</th><th>5 Tage</th><th>1. Tag ggü. SPY</th><th>5 Tage ggü. SPY</th>'+(hasVol?'<th>Volumen ×</th>':'')+(hasPm?'<th>Umsatz ggü. VJ</th><th>EPS</th><th class="zr-l">Ausblick</th>':'')+'</tr></thead><tbody>'+
      E.slice().reverse().map(e=>{const i=E.indexOf(e);return '<tr data-e="'+i+'"'+(hiE===i?' class="on"':'')+'><td>'+(e.url?'<a href="'+esc(e.url)+'" target="_blank" rel="noopener">'+wt(e.lok.d)+' '+fd(e.lok.d)+'</a>':wt(e.lok.d)+' '+fd(e.lok.d))+' <span class="zr-mut">'+esc(e.lok.hh)+' '+esc(e.S.z)+'</span>'+(e.unsicher?' <span class="zr-flag" title="SEC-Eingang bei Nicht-US-Werten oft nach der eigentlichen Veröffentlichung">unsicher</span>':'')+'</td>'+
        '<td class="zr-l zr-o">'+esc(e.zeit)+'</td>'+
        (e.fehlt?'<td class="zr-l zr-na" colspan="'+(6+(hasVol?1:0))+'">'+esc(e.fehlt)+'</td>':'<td class="zr-l zr-o">'+wt(e.tag)+' '+fd(e.tag)+'</td><td class="'+cls(e.gap)+'">'+pc(e.gap)+'</td><td class="'+cls(e.r1)+'"><b>'+pc(e.r1)+'</b></td><td class="'+cls(e.r5)+'">'+(e.r5!=null?pc(e.r5):'<span class="zr-na">läuft</span>')+'</td>'+
          '<td class="'+cls(e.x1)+'">'+pc(e.x1)+'</td><td class="'+cls(e.x5)+'">'+pc(e.x5)+'</td>'+(hasVol?'<td>'+(e.vol!=null?nf(e.vol,1):'<span class="zr-na">–</span>')+'</td>':''))+
        (hasPm?'<td>'+(e.pm&&e.pm.umsatz_yoy!=null?(e.pm.umsatz_yoy>0?'+':'')+nf(e.pm.umsatz_yoy,0)+' %':'<span class="zr-na">–</span>')+'</td><td>'+(e.pm&&e.pm.eps!=null?nf(e.pm.eps,2):'<span class="zr-na">–</span>')+'</td><td class="zr-l">'+(e.pm&&e.pm.prognose?esc(e.pm.prognose):'<span class="zr-na">–</span>')+'</td>':'')+'</tr>'}).join('')+
      '</tbody></table></div><p class="zr-cap" style="margin-top:6px">Uhrzeit in Börsenzeit ('+esc((E[0]||{}).S?E[0].S.z:'ET')+'). Volumen × aus <code>quant.reaktionen</code> (nur jüngere Termine), Umsatz/EPS/Ausblick aus der Pressemitteilung (<code>quant.werte[T].pm</code>, nur die letzten zwei).</p>'}

  /* --- Suche --- */
  let sugL=[],sugI=-1;
  function sug(){const qv=$('[data-r=q]').value.trim().toUpperCase(),box=$('[data-r=sug]');if(!qv){box.style.display='none';return}
    const a=Object.values(UM),s1=a.filter(u=>u.ticker.toUpperCase().startsWith(qv)),s2=a.filter(u=>!s1.includes(u)&&String(u.name).toUpperCase().includes(qv));
    sugL=s1.concat(s2).sort((x,y)=>(MIT.includes(y.ticker)?1:0)-(MIT.includes(x.ticker)?1:0)).slice(0,8);sugI=sugL.length?0:-1;
    box.innerHTML=sugL.length?sugL.map((u,i)=>'<button type="button" data-pick="'+esc(u.ticker)+'"'+(i===0?' class="on"':'')+'><b>'+esc(u.ticker)+'</b><span>'+esc(u.name)+(MIT.includes(u.ticker)?' · '+events(u.ticker).length+' Termine':' · ohne Historie')+'</span></button>').join(''):'<button type="button" disabled><span>kein Treffer</span></button>';box.style.display='block'}
  function pick(t){st.t=t;hiE=-1;save();ov();det();}

  /* --- Ereignisse --- */
  on(el,'input',e=>{if(e.target.dataset.r==='q')sug()});
  on(el,'keydown',e=>{const t=e.target;
    if(t.dataset.r==='q'){const box=$('[data-r=sug]');if(e.key==='ArrowDown'||e.key==='ArrowUp'){if(!sugL.length)return;e.preventDefault();sugI=(sugI+(e.key==='ArrowDown'?1:-1)+sugL.length)%sugL.length;box.querySelectorAll('button').forEach((b,i)=>b.classList.toggle('on',i===sugI))}
      else if(e.key==='Enter'){e.preventDefault();if(sugL[sugI])pick(sugL[sugI].ticker)}else if(e.key==='Escape')box.style.display='none';return}
    if(e.key==='Enter'&&t.matches('tr[data-t]')){pick(t.dataset.t);$('[data-r=det]').scrollIntoView({block:'start',behavior:'smooth'})}});
  on(document,'click',e=>{const s=$('[data-r=sug]');if(s&&!e.target.closest('.zr-srch'))s.style.display='none'});
  on(el,'click',e=>{const b=e.target.closest('button,th[data-s],tr[data-t],g[data-e],tr[data-e]');if(!b||!el.contains(b))return;
    if(e.target.closest('a'))return;
    if(b.dataset.pick){pick(b.dataset.pick);return}
    if(b.dataset.modus){st.modus=b.dataset.modus;st.sort=st.modus==='alle'?{k:'abs',d:-1}:{k:'datum',d:1};save();ov();return}
    if(b.dataset.fen){st.fen=+b.dataset.fen;st.modus='kommend';save();ov();return}
    if(b.dataset.rel!=null){st.rel=b.dataset.rel==="1";save();ov();det();return}
    if(b.dataset.s){const k=b.dataset.s;st.sort=st.sort.k===k?{k,d:-st.sort.d}:{k,d:['t','datum','zeit','quelle','in'].includes(k)?1:-1};save();ov();return}
    if(b.dataset.t){pick(b.dataset.t);$('[data-r=det]').scrollIntoView({block:'start',behavior:'smooth'});return}
    if(b.dataset.e!=null){const i=+b.dataset.e;hiE=hiE===i?-1:i;const E=evOf(st.t);if(E){pfad(E);tab(E)}return}});
  on(el,'pointermove',e=>{const g=e.target.closest&&e.target.closest('g[data-e]');if(!g||!el.contains(g)){tip.style.display='none';return}
    const E=evOf(st.t);if(!E)return;const ev=E[+g.dataset.e];if(!ev||ev.r1==null)return;
    tip.innerHTML='<b>'+esc(st.t)+'</b> · Meldung '+wt(ev.lok.d)+' '+fd(ev.lok.d)+' '+esc(ev.lok.hh)+' '+esc(ev.S.z)+' ('+esc(ev.zeit)+')<br>Reaktionstag '+wt(ev.tag)+' '+fd(ev.tag)+
      '<br>Lücke <b>'+pc(ev.gap)+'</b> · 1. Tag <b>'+pc(ev.r1)+'</b> · 5 Tage <b>'+(ev.r5!=null?pc(ev.r5):'läuft')+'</b><br>ggü. SPY: 1. Tag '+pc(ev.x1)+' · 5 Tage '+pc(ev.x5)+
      (ev.pm&&ev.pm.umsatz_yoy!=null?'<br>Umsatz ggü. VJ '+(ev.pm.umsatz_yoy>0?'+':'')+nf(ev.pm.umsatz_yoy,0)+' %':'')+(ev.unsicher?'<br><span class="zr-flag">Zeitpunkt unsicher (SEC-Eingang)</span>':'');place(e)});
  on(el,'pointerleave',()=>{tip.style.display='none'});
  on(window,'scroll',()=>{tip.style.display='none'},{passive:true});
  if(window.ResizeObserver){let lw=el.clientWidth;const ro=new ResizeObserver(()=>{const w=el.clientWidth;if(Math.abs(w-lw)>30){lw=w;const b=$('[data-r=det]');if(b&&b._draw)b._draw()}});ro.observe(el);ac.signal.addEventListener('abort',()=>ro.disconnect())}
  ov();det();
}

(window.deskMods=window.deskMods||{})['reaktionen']={titel:'Zahlen-Reaktionen',kurz:'Wie stark reagieren Kurse auf Quartalszahlen? Historie je Wert und anstehende Termine',icon:'calendar-days',render};
})();
