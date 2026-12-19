/* Analyst-Desk · Modul „Screener“ (19.12.2026)
   Doppel-Regler je Kennzahl mit Verteilung, Mehrfachauswahl Sektor/Region/Signal, Live-Trefferzahl,
   sortierbare Ergebnistabelle und Streudiagramm. Nur Daten aus window.D (data.json); nichts wird erfunden –
   fehlt einem Wert eine Kennzahl, fällt er bei aktivem Filter auf diese Kennzahl heraus (Zahl wird angezeigt).
   Filter bleiben in localStorage 'desk-screener'. Vorwärtstest, keine Anlageberatung. */
(function(){
'use strict';
const KEY='desk-screener';

/* ---------- Format ---------- */
const MINUS='\u2212';
const nfc={};
const nf=(v,d)=>{if(Math.abs(v)<0.5*Math.pow(10,-d))v=0;const k=d;if(!nfc[k])nfc[k]=new Intl.NumberFormat('de-DE',{minimumFractionDigits:d,maximumFractionDigits:d});return nfc[k].format(v).replace('-',MINUS)};
const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const ic=n=>'<svg class="ic" aria-hidden="true"><use href="#i-'+n+'"/></svg>';
const ok=v=>v!=null&&isFinite(v);

/* ---------- Kennzahlen (nur Felder, die es in data.json gibt) ---------- */
/* t: pct (Anteil → %), num, int, mrd (Mio. → Mrd.), usd (USD → Mio. $), tage
   s: Vorzeichen farbig (nur Kursrichtung), log: logarithmische Skala, d: Nachkommastellen */
const G_KURS='Kurs & Trend (Yahoo-Kurse, Radar)',G_BEW='Bewertung (Finnhub)',G_ANA='Analysten (Finnhub)',G_SEC='Quartalszahlen (SEC XBRL)',G_TER='Termine & Insider';
const M=[
  {k:'r1w',l:'Rendite 1 Woche',g:G_KURS,t:'pct',s:1,d:1,get:c=>c.R&&c.R.r_1w,q:'quant.radar[].r_1w'},
  {k:'r1m',l:'Rendite 1 Monat',g:G_KURS,t:'pct',s:1,d:1,get:c=>c.R&&c.R.r_1m,q:'quant.radar[].r_1m'},
  {k:'r3m',l:'Rendite 3 Monate',g:G_KURS,t:'pct',s:1,d:1,get:c=>c.R&&c.R.r_3m,q:'quant.radar[].r_3m'},
  {k:'r6m',l:'Rendite 6 Monate',g:G_KURS,t:'pct',s:1,d:1,get:c=>c.R&&c.R.r_6m,q:'quant.radar[].r_6m'},
  {k:'r12m',l:'Rendite 12 Monate',g:G_KURS,t:'pct',s:1,d:1,get:c=>c.R&&c.R.r_12m,q:'quant.radar[].r_12m'},
  {k:'rs3m',l:'Relative Stärke 3 M',g:G_KURS,t:'pct',s:1,d:1,get:c=>c.R&&c.R.rs_3m,q:'quant.radar[].rs_3m'},
  {k:'d50',l:'Abstand 50-Tage-Linie',g:G_KURS,t:'pct',s:1,d:1,get:c=>c.R&&c.R.sma50?c.R.schluss/c.R.sma50-1:null,q:'radar schluss/sma50 − 1'},
  {k:'d200',l:'Abstand 200-Tage-Linie',g:G_KURS,t:'pct',s:1,d:1,get:c=>c.R&&c.R.sma200?c.R.schluss/c.R.sma200-1:null,q:'radar schluss/sma200 − 1'},
  {k:'hoch',l:'Abstand 52-W-Hoch',g:G_KURS,t:'pct',s:1,d:1,get:c=>c.R&&c.R.abst_hoch,q:'quant.radar[].abst_hoch'},
  {k:'tief',l:'Über 52-W-Tief',g:G_KURS,t:'pct',s:1,d:1,get:c=>c.R&&c.R.abst_tief,q:'quant.radar[].abst_tief'},
  {k:'rsi',l:'RSI 14',g:G_KURS,t:'num',d:0,get:c=>c.R&&c.R.rsi14,q:'quant.radar[].rsi14'},
  {k:'vola',l:'Volatilität 20 T (annualisiert)',g:G_KURS,t:'pct',d:0,get:c=>c.R&&c.R.vol_20d,q:'quant.radar[].vol_20d'},
  {k:'atr',l:'ATR in % vom Kurs',g:G_KURS,t:'pct',d:1,get:c=>c.R&&c.R.atr_pct,q:'quant.radar[].atr_pct'},
  {k:'liq',l:'Handelsumsatz Ø 20 T',g:G_KURS,t:'usd',log:1,d:0,get:c=>c.R&&c.R.umsatz_usd_20d,q:'quant.radar[].umsatz_usd_20d'},
  {k:'volr',l:'Volumen letzter Tag ggü. Ø 20 T',g:G_KURS,t:'num',d:2,get:c=>c.R&&c.R.vol_ratio,q:'quant.radar[].vol_ratio'},
  {k:'tv',l:'Trend-Template (0–8 Punkte)',g:G_KURS,t:'int',d:0,get:c=>c.R&&c.R.tv_long,q:'quant.radar[].tv_long'},
  {k:'radar',l:'Radar-Punkte (0–100)',g:G_KURS,t:'num',d:0,get:c=>c.R&&ok(c.R.score)?c.R.score*100:null,q:'quant.radar[].score'},
  {k:'mcap',l:'Börsenwert',g:G_BEW,t:'mrd',log:1,d:1,get:c=>c.B&&c.B.boersenwert_mio,q:'quant.finnhub[T].bewertung.boersenwert_mio'},
  {k:'kgv',l:'KGV erwartet',g:G_BEW,t:'num',d:1,get:c=>c.B&&c.B.kgv_erwartet,q:'quant.finnhub[T].bewertung.kgv_erwartet'},
  {k:'kgvt',l:'KGV letzte 12 M',g:G_BEW,t:'num',d:1,get:c=>c.B&&c.B.kgv_ttm,q:'quant.finnhub[T].bewertung.kgv_ttm'},
  {k:'eve',l:'EV/EBITDA',g:G_BEW,t:'num',d:1,get:c=>c.B&&c.B.ev_ebitda,q:'quant.finnhub[T].bewertung.ev_ebitda'},
  {k:'evu',l:'EV/Umsatz',g:G_BEW,t:'num',d:1,get:c=>c.B&&c.B.ev_umsatz,q:'quant.finnhub[T].bewertung.ev_umsatz'},
  {k:'div',l:'Dividendenrendite',g:G_BEW,t:'pct',d:1,get:c=>c.B&&ok(c.B.dividende_pct)?c.B.dividende_pct/100:null,q:'quant.finnhub[T].bewertung.dividende_pct'},
  {k:'beta',l:'Beta',g:G_BEW,t:'num',d:2,get:c=>c.B&&c.B.beta,q:'quant.finnhub[T].bewertung.beta'},
  {k:'epsw',l:'EPS-Wachstum',g:G_BEW,t:'pct',d:0,get:c=>c.B&&ok(c.B.eps_wachstum_pct)?c.B.eps_wachstum_pct/100:null,q:'quant.finnhub[T].bewertung.eps_wachstum_pct'},
  {k:'kauf',l:'Analysten-Kaufquote',g:G_ANA,t:'pct',d:0,get:c=>c.E&&c.E.n?c.E.kaufen/c.E.n:null,q:'quant.finnhub[T].empfehlung.kaufen / n'},
  {k:'anz',l:'Analysten (Anzahl)',g:G_ANA,t:'int',d:0,get:c=>c.E&&c.E.n,q:'quant.finnhub[T].empfehlung.n'},
  {k:'serie',l:'Positive EPS-Überraschungen in Folge',g:G_ANA,t:'int',d:0,get:c=>c.H&&c.H.serie_positiv,q:'quant.finnhub[T].serie_positiv'},
  {k:'ums',l:'Umsatzwachstum ggü. Vorjahr',g:G_SEC,t:'pct',d:1,get:c=>c.F&&c.F.umsatz_yoy,q:'quant.fundamentals[].umsatz_yoy'},
  {k:'opm',l:'Operative Marge',g:G_SEC,t:'pct',d:1,get:c=>c.F&&c.F.op_marge,q:'quant.fundamentals[].op_marge'},
  {k:'nm',l:'Nettomarge',g:G_SEC,t:'pct',d:1,get:c=>c.F&&c.F.netto_marge,q:'quant.fundamentals[].netto_marge'},
  {k:'fcf',l:'Free-Cashflow-Marge (Quartal)',g:G_SEC,t:'pct',d:1,get:c=>c.F&&ok(c.F.op_cashflow_q)&&ok(c.F.capex_q)&&c.F.umsatz_q?(c.F.op_cashflow_q-c.F.capex_q)/c.F.umsatz_q:null,q:'fundamentals (op_cashflow_q − capex_q) / umsatz_q'},
  {k:'akt',l:'Aktienanzahl ggü. Vorjahr',g:G_SEC,t:'pct',d:1,get:c=>c.F&&c.F.aktien_yoy,q:'quant.fundamentals[].aktien_yoy'},
  {k:'ter',l:'Tage bis zu den nächsten Zahlen',g:G_TER,t:'tage',d:0,get:c=>c.T?c.T:null,q:'quant.termine[T].datum'},
  {k:'ik',l:'Insider-Käufe (Anzahl)',g:G_TER,t:'int',d:0,get:c=>c.N&&c.N.kaeufe,q:'quant.insider[].kaeufe'}
];
const MK={};M.forEach(m=>MK[m.k]=m);

/* Voreinstellungen – nur Filterkombinationen, die anschließend als Regler sichtbar und änderbar sind */
const PRE=[
  {n:'Momentum',f:{rs3m:[0.10,null],d200:[0,null],hoch:[-0.10,null]}},
  {n:'Qualität günstig',f:{opm:[0.15,null],kgv:[0,20],ums:[0,null]}},
  {n:'Überverkauft',f:{rsi:[null,35],d50:[null,-0.05]}},
  {n:'Nahe 52-W-Hoch',f:{hoch:[-0.03,null],d200:[0,null]}},
  {n:'Wachstum',f:{ums:[0.20,null],epsw:[0.20,null]}},
  {n:'Analysten-Favoriten',f:{kauf:[0.8,null],anz:[15,null]}},
  {n:'Dividende, ruhig',f:{div:[0.025,null],beta:[null,1]}},
  {n:'Long-Signale',f:{radar:[50,null]},sig:['LONG']}
];

/* ---------- Format je Kennzahl ---------- */
function unitMul(m){return m.t==='pct'?100:m.t==='mrd'?1/1000:m.t==='usd'?1e-6:1}
function unitSuf(m){return m.t==='pct'?' %':m.t==='mrd'?' Mrd.':m.t==='usd'?' Mio. $':m.t==='tage'?' T':''}
function fv(m,v,signed){if(!ok(v))return '–';let x=v*unitMul(m),d=m.d;
  if(m.t==='mrd')d=Math.abs(x)>=100?0:Math.abs(x)>=10?1:2;
  if(m.t==='usd')d=Math.abs(x)>=100?0:Math.abs(x)>=10?1:2;
  const s=nf(x,d);return (signed&&x>0?'+':'')+s+unitSuf(m)}
function parseDe(s){s=String(s).trim().replace(/\s/g,'').replace(/[\u2212\u2013]/g,'-').replace(/[%a-zA-Z.$]*$/,'');if(!s)return null;
  if(s.includes(','))s=s.replace(/\./g,'').replace(',','.');const v=parseFloat(s);return isFinite(v)?v:null}

/* ---------- Daten ---------- */
let ROWS=null,DOM={},STAND='';
function build(){
  const D=window.D||{},q=D.quant||{};
  const R={},I={},F={},N={},S={};
  (q.radar||[]).forEach(x=>R[x.ticker]=x);(q.instrumente||[]).forEach(x=>I[x.ticker]=x);
  (q.fundamentals||[]).forEach(x=>F[x.ticker]=x);(q.insider||[]).forEach(x=>N[x.ticker]=x);(q.signale||[]).forEach(x=>S[x.ticker]=x);
  const H=q.finnhub||{},TE=q.termine||{},t0=new Date();t0.setHours(0,0,0,0);
  STAND=D.stand||'';
  ROWS=(D.universe||[]).map(u=>{const t=u.ticker,h=H[t]||null,ins=I[t]||{},te=TE[t];
    let td=null;if(te&&te.datum){const d=new Date(te.datum+'T00:00:00');td=Math.round((d-t0)/864e5)}
    const c={R:R[t],B:h&&h.bewertung,E:h&&h.empfehlung,H:h,F:F[t],N:N[t],T:td};
    const v={};M.forEach(m=>{let x=m.get(c);v[m.k]=ok(x)?+x:null});
    const sg=S[t];
    return {t,n:u.name||t,sek:u.sector||'–',reg:ins.region||u.markt||'–',kl:ins.klasse||'–',scal:ins.scalable||'',
      sig:sg?sg.richtung:null,sigSt:sg?sg.staerke:'',ter:te?te.datum:'',w:ins.waehrung||u.waehrung||'',kurs:R[t]?R[t].schluss:null,v}});
  DOM={};M.forEach(m=>{DOM[m.k]=domain(m)});
}
function tr(m,v){return m.log?(v>0?Math.log10(v):null):v}
function untr(m,x){return m.log?Math.pow(10,x):x}
function quant(a,p){if(!a.length)return null;const i=(a.length-1)*p,lo=Math.floor(i),hi=Math.ceil(i);return a[lo]+(a[hi]-a[lo])*(i-lo)}
function domain(m){
  const a=ROWS.map(r=>r.v[m.k]).filter(ok).map(v=>tr(m,v)).filter(ok).sort((x,y)=>x-y);
  if(!a.length)return null;
  let lo,hi;if(m.t==='int'||m.t==='tage'){lo=a[0];hi=quant(a,.98)}else{lo=quant(a,.02);hi=quant(a,.98)}
  PRE.forEach(p=>{const b=p.f[m.k];if(b)b.forEach(x=>{if(ok(x)){const y=tr(m,x);if(ok(y)){lo=Math.min(lo,y);hi=Math.max(hi,y)}}})});
  if(hi-lo<1e-9){hi=lo+1}
  return {lo,hi,n:a.length,min:a[0],max:a[a.length-1]};
}
function niceStep(x){const e=Math.pow(10,Math.floor(Math.log10(x))),f=x/e;return (f<1.5?1:f<3.5?2:f<7.5?5:10)*e}
function rnd(m,v){/* auf sinnvolle Schritte runden, im Rohformat */
  if(!ok(v))return v;
  if(m.log){const e=Math.pow(10,Math.floor(Math.log10(Math.abs(v)))-1);return Math.round(v/e)*e}
  if(m.t==='int'||m.t==='tage')return Math.round(v);
  const d=DOM[m.k],st=niceStep((d.hi-d.lo)/120);return Math.round(v/st)*st}
const P0=0,P1=1000;
function pos2val(m,p){const d=DOM[m.k];if(p<=P0||p>=P1)return null;return rnd(m,untr(m,d.lo+(d.hi-d.lo)*(p-1)/(P1-2)))}
function val2pos(m,v,isLo){const d=DOM[m.k];if(!ok(v))return isLo?P0:P1;const x=tr(m,v);if(!ok(x))return isLo?P0:P1;
  const p=1+Math.round((x-d.lo)/(d.hi-d.lo)*(P1-2));return Math.max(1,Math.min(P1-1,p))}

/* ---------- Zustand ---------- */
const DEF={f:{r3m:[null,null],d200:[null,null],rsi:[null,null],mcap:[null,null]},sek:[],reg:[],sig:[],kl:[],scal:false,q:'',sort:{k:'r3m',d:-1},sx:'d200',sy:'r3m',ans:'tab',pre:''};
let st=null;
function load(){try{const x=JSON.parse(localStorage.getItem(KEY)||'null');if(x&&x.f){const f={};Object.keys(x.f).forEach(k=>{if(MK[k]&&Array.isArray(x.f[k]))f[k]=[ok(x.f[k][0])?+x.f[k][0]:null,ok(x.f[k][1])?+x.f[k][1]:null]});
    return Object.assign(JSON.parse(JSON.stringify(DEF)),x,{f,sx:MK[x.sx]?x.sx:DEF.sx,sy:MK[x.sy]?x.sy:DEF.sy})}}catch(e){}return JSON.parse(JSON.stringify(DEF))}
function save(){try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}}

/* ---------- Filterlogik ---------- */
function passF(r,k){const b=st.f[k];if(!b)return true;if(b[0]==null&&b[1]==null)return true;const v=r.v[k];if(!ok(v))return false;
  return (b[0]==null||v>=b[0]-1e-12)&&(b[1]==null||v<=b[1]+1e-12)}
function activeF(){return Object.keys(st.f).filter(k=>{const b=st.f[k];return b&&(b[0]!=null||b[1]!=null)})}
function passCat(r,skip){
  if(skip!=='sek'&&st.sek.length&&!st.sek.includes(r.sek))return false;
  if(skip!=='reg'&&st.reg.length&&!st.reg.includes(r.reg))return false;
  if(skip!=='sig'&&st.sig.length&&!st.sig.includes(r.sig||'–'))return false;
  if(skip!=='kl'&&st.kl.length&&!st.kl.includes(r.kl))return false;
  if(st.scal&&r.scal!=='angenommen')return false;
  if(st.q){const q=st.q.toUpperCase();if(!r.t.toUpperCase().includes(q)&&!String(r.n).toUpperCase().includes(q))return false}
  return true}
function passAll(r,skipF,skipC){if(!passCat(r,skipC))return false;for(const k of activeF())if(k!==skipF&&!passF(r,k))return false;return true}

/* ---------- CSS ---------- */
const CSS=`
.sc2{display:grid;gap:14px;color:var(--ink);font-size:14px;min-width:0}
.sc2 *{box-sizing:border-box}
.sc2-pan{background:var(--pan);border:1px solid var(--line);border-radius:var(--r);padding:14px 16px;min-width:0}
.sc2-hd{display:flex;align-items:baseline;gap:10px 16px;flex-wrap:wrap;margin:0 0 10px}
.sc2-hd h3{font:650 16px/1.25 var(--fd,inherit);margin:0;letter-spacing:-.01em}
.sc2-mut{color:var(--mut);font-size:12.5px}
.sc2-btn{font:inherit;font-size:13px;line-height:1.3;color:var(--ink);background:var(--pan);border:1px solid var(--line);border-radius:var(--r2);padding:5px 10px;cursor:pointer;display:inline-flex;align-items:center;gap:6px}
.sc2-btn:hover{border-color:var(--acc)}
.sc2-btn:focus-visible,.sc2 input:focus-visible,.sc2 select:focus-visible{outline:2px solid var(--acc);outline-offset:1px}
.sc2-btn[aria-pressed=true]{border-color:var(--acc);background:color-mix(in srgb,var(--acc) 11%,var(--pan))}
.sc2-btn .ic{width:15px;height:15px}
.sc2-btn.sc2-x{padding:2px 5px;border-color:transparent;color:var(--mut)}
.sc2-btn.sc2-x:hover{color:var(--ink);border-color:var(--line)}
.sc2-row{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.sc2-top{display:grid;grid-template-columns:1fr auto;gap:12px;align-items:center}
.sc2-cnt{font:700 28px/1 var(--fd,inherit);letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.sc2-cnt small{font:500 13px/1.2 var(--ff,inherit);color:var(--mut);letter-spacing:0;margin-left:6px}
.sc2-in{font:inherit;font-size:13.5px;color:var(--ink);background:var(--pan);border:1px solid var(--line);border-radius:var(--r2);padding:6px 9px;min-width:0}
.sc2-sel{font:inherit;font-size:13px;color:var(--ink);background:var(--pan);border:1px solid var(--line);border-radius:var(--r2);padding:5px 8px;max-width:100%}
.sc2-cat{display:grid;grid-template-columns:96px 1fr;gap:6px 12px;align-items:start;padding:7px 0;border-top:1px solid var(--line)}
.sc2-cat:first-child{border-top:0;padding-top:0}
.sc2-cat>b{font-size:12.5px;font-weight:600;color:var(--mut);padding-top:5px}
.sc2-tg{font:inherit;font-size:12.5px;line-height:1.25;color:var(--ink);background:transparent;border:1px solid var(--line);border-radius:var(--r2);padding:4px 8px;cursor:pointer}
.sc2-tg span{color:var(--mut);margin-left:5px;font-variant-numeric:tabular-nums}
.sc2-tg[aria-pressed=true]{border-color:var(--acc);background:color-mix(in srgb,var(--acc) 12%,var(--pan))}
.sc2-tg[aria-pressed=true] span{color:var(--ink)}
.sc2-tg.sc2-z{opacity:.5}
.sc2-chk{display:inline-flex;align-items:center;gap:6px;font-size:13px;cursor:pointer}
.sc2-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:10px}
.sc2-card{border:1px solid var(--line);border-radius:var(--r2);padding:9px 11px 9px;background:var(--pan);min-width:0}
.sc2-card.on{border-color:color-mix(in srgb,var(--acc) 50%,var(--line))}
.sc2-ch{display:flex;align-items:center;gap:6px;min-width:0}
.sc2-ch b{font-size:13px;font-weight:600;flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.sc2-lab{font-size:12.5px;color:var(--mut);font-variant-numeric:tabular-nums;white-space:nowrap}
.sc2-card.on .sc2-lab{color:var(--acc)}
.sc2-hw{padding:0 6px;margin-top:6px}
.sc2-hist{display:block;width:100%;height:38px}
.sc2-rng{position:relative;height:20px;margin-top:-2px}
.sc2-trk{position:absolute;left:6px;right:6px;top:9px;height:2px;background:var(--line)}
.sc2-fil{position:absolute;top:0;height:2px;background:var(--acc)}
.sc2-rng input{position:absolute;inset:0;width:100%;height:20px;margin:0;background:none;pointer-events:none;-webkit-appearance:none;appearance:none}
.sc2-rng input::-webkit-slider-runnable-track{background:none;height:20px}
.sc2-rng input::-moz-range-track{background:none}
.sc2-rng input::-webkit-slider-thumb{pointer-events:auto;-webkit-appearance:none;appearance:none;width:12px;height:18px;margin-top:1px;border-radius:3px;background:var(--pan);border:1.5px solid var(--acc);cursor:ew-resize}
.sc2-rng input::-moz-range-thumb{pointer-events:auto;width:10px;height:16px;border-radius:3px;background:var(--pan);border:1.5px solid var(--acc);cursor:ew-resize}
.sc2-mm{display:grid;grid-template-columns:1fr auto 1fr;gap:6px;align-items:center;margin-top:5px;font-size:12px;color:var(--mut)}
.sc2-mm input{width:100%;font:inherit;font-size:12.5px;font-variant-numeric:tabular-nums;color:var(--ink);background:var(--pan2);border:1px solid var(--line);border-radius:var(--r2);padding:3px 6px}
.sc2-mm input:last-child{text-align:right}
.sc2-meta{display:flex;justify-content:space-between;gap:8px;font-size:11.5px;color:var(--mut);margin-top:4px}
.sc2-add{border:1px dashed var(--line);border-radius:var(--r2);padding:10px 11px;display:grid;gap:6px;align-content:start;font-size:12.5px;color:var(--mut)}
.sc2-tabs{display:flex;gap:0;border-bottom:1px solid var(--line);margin:-2px 0 10px}
.sc2-tab{font:inherit;font-size:13.5px;background:none;border:0;border-bottom:2px solid transparent;color:var(--mut);padding:6px 12px 7px;cursor:pointer;display:inline-flex;gap:6px;align-items:center}
.sc2-tab[aria-selected=true]{color:var(--ink);border-bottom-color:var(--acc);font-weight:600}
.sc2-tw{overflow-x:auto;-webkit-overflow-scrolling:touch;max-height:640px;overflow-y:auto;border:1px solid var(--line);border-radius:var(--r2)}
table.sc2-t{width:100%;border-collapse:separate;border-spacing:0;font-size:13px}
.sc2-t th{position:sticky;top:0;z-index:1;background:var(--pan2);text-align:right;font-weight:600;font-size:12px;color:var(--mut);padding:7px 9px;border-bottom:1px solid var(--line);white-space:nowrap;cursor:pointer;user-select:none}
.sc2-t th:hover{color:var(--ink)}
.sc2-t th[aria-sort]{color:var(--ink)}
.sc2-t th .ic{width:12px;height:12px;vertical-align:-1px;margin-left:2px}
.sc2-t td{padding:6px 9px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.sc2-t th:first-child,.sc2-t td:first-child{text-align:left;position:sticky;left:0;background:var(--pan);z-index:0}
.sc2-t th:first-child{z-index:2;background:var(--pan2)}
.sc2-t td.sc2-l,.sc2-t th.sc2-l{text-align:left}
.sc2-t tbody tr:hover td{background:var(--pan2)}
.sc2-t a{color:var(--ink);font-weight:650;text-decoration:none}
.sc2-t a:hover{text-decoration:underline}
.sc2-t .sc2-nm{color:var(--mut);font-weight:400;margin-left:6px;font-size:12px}
.sc2-t tr:last-child td{border-bottom:0}
.sc2-up{color:var(--moss)}.sc2-dn{color:var(--brick)}.sc2-na{color:var(--mut)}
.sc2-scw{position:relative}
.sc2-sc{display:block;width:100%;height:auto;touch-action:manipulation}
.sc2-sc text{font-size:11px;fill:var(--mut);font-family:inherit}
.sc2-tip{position:fixed;z-index:60;pointer-events:none;background:var(--pan);color:var(--ink);border:1px solid var(--line);border-radius:var(--r2);padding:7px 9px;font-size:12.5px;line-height:1.4;max-width:260px;display:none}
.sc2-tip b{font-weight:700}
.sc2-axes{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;margin-bottom:8px;font-size:12.5px;color:var(--mut)}
.sc2-note{font-size:12px;color:var(--mut);margin:0;line-height:1.5}
.sc2-more{margin-top:8px}
@media (max-width:640px){
 .sc2-pan{padding:12px 11px}
 .sc2-top{grid-template-columns:1fr}
 .sc2-cat{grid-template-columns:1fr;gap:4px}
 .sc2-cat>b{padding-top:0}
 .sc2-grid{grid-template-columns:1fr}
 .sc2-cnt{font-size:24px}
}
html[data-skin=term] .sc2-cnt{font-family:var(--mono,monospace)}
html .sc2 .sc2-rng input[type=range]{background:transparent!important;border:0!important}
`;
function css(){if(!document.getElementById('mod-screener-css')){const s=document.createElement('style');s.id='mod-screener-css';s.textContent=CSS;document.head.appendChild(s)}}

/* ---------- Ansicht ---------- */
const CATS=[['sek','Sektor'],['reg','Region'],['sig','Signal'],['kl','Klasse']];
const SIGL={LONG:'Long',SHORT:'Short',NEUTRAL:'Neutral','–':'ohne'};
function catVals(k){const s=new Map();ROWS.forEach(r=>{const v=k==='sig'?(r.sig||'–'):r[k];s.set(v,(s.get(v)||0)+1)});
  const a=[...s.keys()];if(k==='sig'){const o=['LONG','SHORT','NEUTRAL','–'];return a.sort((x,y)=>o.indexOf(x)-o.indexOf(y))}
  return a.sort((x,y)=>s.get(y)-s.get(x)||String(x).localeCompare(String(y),'de'))}

function render(el){
  if(!window.D||!window.D.universe){el.innerHTML='<p class="sc2-note">Daten werden geladen …</p>';window.addEventListener('desk-data',()=>render(el),{once:true});return}
  css();build();st=load();
  if(el._sc2)el._sc2.abort();const ac=new AbortController();el._sc2=ac;const on=(t,ev,f,o)=>t.addEventListener(ev,f,Object.assign({signal:ac.signal},o||{}));
  el.innerHTML='<div class="sc2">'+
    '<div class="sc2-pan"><div class="sc2-top"><div><div class="sc2-hd"><h3>Voreinstellungen</h3><span class="sc2-mut">setzen nur Regler – alles bleibt änderbar</span></div>'+
      '<div class="sc2-row" data-r="pre">'+PRE.map((p,i)=>'<button type="button" class="sc2-btn" data-pre="'+i+'" aria-pressed="false">'+esc(p.n)+'</button>').join('')+
      '<button type="button" class="sc2-btn" data-act="reset">'+ic('refresh-cw')+'Zurücksetzen</button></div></div>'+
      '<div style="text-align:right"><div class="sc2-cnt" data-r="cnt">–</div><div class="sc2-mut" data-r="cnt2"></div></div></div></div>'+
    '<div class="sc2-pan"><div class="sc2-cat"><b>Suche</b><div class="sc2-row"><input class="sc2-in" data-r="q" type="search" placeholder="Ticker oder Name" style="width:220px" aria-label="Ticker oder Name"><label class="sc2-chk"><input type="checkbox" data-r="scal"> nur Scalable-handelbar (angenommen)</label></div></div>'+
      CATS.map(([k,l])=>'<div class="sc2-cat"><b>'+l+'</b><div class="sc2-row" data-cat="'+k+'"></div></div>').join('')+'</div>'+
    '<div class="sc2-pan"><div class="sc2-hd"><h3>Kennzahlen</h3><span class="sc2-mut">Balken = Verteilung im Universum; kräftig = erfüllt alle übrigen Filter und liegt im Bereich. Regler ganz außen = offen.</span></div><div class="sc2-grid" data-r="grid"></div></div>'+
    '<div class="sc2-pan"><div class="sc2-tabs" role="tablist"><button class="sc2-tab" role="tab" data-ans="tab">'+ic('rows-3')+'Tabelle</button><button class="sc2-tab" role="tab" data-ans="sc">'+ic('target')+'Streudiagramm</button></div><div data-r="res"></div></div>'+
    '<p class="sc2-note" data-r="note"></p>'+
    '<div class="sc2-tip" data-r="tip"></div></div>';
  const $=s=>el.querySelector(s),tip=$('[data-r=tip]');
  $('[data-r=q]').value=st.q||'';$('[data-r=scal]').checked=!!st.scal;

  /* --- Karten --- */
  function cardHTML(k){const m=MK[k],d=DOM[k];if(!d)return '';
    return '<div class="sc2-card" data-k="'+k+'"><div class="sc2-ch"><b title="'+esc(m.l+' · Quelle: '+m.q)+'">'+esc(m.l)+'</b><span class="sc2-lab" data-r="lab"></span>'+
      '<button type="button" class="sc2-btn sc2-x" data-del="'+k+'" aria-label="'+esc(m.l)+' entfernen" title="entfernen">'+ic('x')+'</button></div>'+
      '<div class="sc2-hw"><svg class="sc2-hist" viewBox="0 0 240 38" preserveAspectRatio="none" aria-hidden="true"></svg></div>'+
      '<div class="sc2-rng"><div class="sc2-trk"><div class="sc2-fil"></div></div><input type="range" min="0" max="1000" step="1" data-h="0" aria-label="'+esc(m.l)+' Untergrenze"><input type="range" min="0" max="1000" step="1" data-h="1" aria-label="'+esc(m.l)+' Obergrenze"></div>'+
      '<div class="sc2-mm"><input data-i="0" inputmode="decimal" placeholder="min" aria-label="Minimum"><span>bis</span><input data-i="1" inputmode="decimal" placeholder="max" aria-label="Maximum"></div>'+
      '<div class="sc2-meta"><span data-r="miss"></span><span>'+esc(unitSuf(m).trim()||(m.t==='int'?'Anzahl':''))+(m.log?' · log. Skala':'')+'</span></div></div>'}
  function addHTML(){const used=new Set(Object.keys(st.f)),gs=[...new Set(M.map(m=>m.g))];
    return '<div class="sc2-add"><span>'+ic('sliders-horizontal')+' Kennzahl hinzufügen</span><select class="sc2-sel" data-r="add" aria-label="Kennzahl hinzufügen"><option value="">auswählen …</option>'+
      gs.map(g=>'<optgroup label="'+esc(g)+'">'+M.filter(m=>m.g===g&&!used.has(m.k)&&DOM[m.k]).map(m=>'<option value="'+m.k+'">'+esc(m.l)+' ('+DOM[m.k].n+')</option>').join('')+'</optgroup>').join('')+'</select>'+
      '<span>'+ROWS.length+' Werte im Universum; nicht jede Kennzahl gibt es für jeden Wert (Zahl in Klammern).</span></div>'}
  function drawCards(){$('[data-r=grid]').innerHTML=Object.keys(st.f).filter(k=>DOM[k]).map(cardHTML).join('')+addHTML();syncCards()}
  function syncCards(){el.querySelectorAll('.sc2-card').forEach(c=>{const k=c.dataset.k,m=MK[k],b=st.f[k],ins=c.querySelectorAll('input[type=range]'),ti=c.querySelectorAll('.sc2-mm input');
    const p0=val2pos(m,b[0],true),p1=val2pos(m,b[1],false);
    ins[0].style.zIndex=p0>500?3:1;ins[1].style.zIndex=2;if(document.activeElement!==ins[0])ins[0].value=p0;if(document.activeElement!==ins[1])ins[1].value=p1;
    const f=c.querySelector('.sc2-fil');f.style.left=(p0/10)+'%';f.style.width=Math.max(0,(p1-p0)/10)+'%';
    [0,1].forEach(i=>{if(document.activeElement!==ti[i])ti[i].value=b[i]==null?'':nf(b[i]*unitMul(m),m.t==='mrd'||m.t==='usd'?1:m.d)});
    c.classList.toggle('on',b[0]!=null||b[1]!=null);
    c.querySelector('[data-r=lab]').textContent=b[0]==null&&b[1]==null?'alle':b[0]==null?'≤ '+fv(m,b[1]):b[1]==null?'≥ '+fv(m,b[0]):fv(m,b[0])+' – '+fv(m,b[1])})}

  /* --- Histogramme --- */
  function drawHist(){const NB=30;el.querySelectorAll('.sc2-card').forEach(c=>{const k=c.dataset.k,m=MK[k],d=DOM[k],b=st.f[k];
    const all=new Array(NB).fill(0),oth=new Array(NB).fill(0);let miss=0,missOth=0;
    ROWS.forEach(r=>{const v=r.v[k],po=passAll(r,k);if(!ok(v)){miss++;return}const x=tr(m,v);if(!ok(x))return;
      let i=Math.floor((x-d.lo)/(d.hi-d.lo)*NB);i=Math.max(0,Math.min(NB-1,i));all[i]++;if(po)oth[i]++});
    const mx=Math.max(1,...all),bw=240/NB,lo=b[0]==null?-Infinity:tr(m,b[0]),hi=b[1]==null?Infinity:tr(m,b[1]);
    let s='';for(let i=0;i<NB;i++){const x0=d.lo+(d.hi-d.lo)*i/NB,x1=d.lo+(d.hi-d.lo)*(i+1)/NB,inR=x1>lo&&x0<hi,h=all[i]/mx*36,ho=oth[i]/mx*36;
      if(all[i])s+='<rect x="'+(i*bw+.6).toFixed(2)+'" y="'+(38-h).toFixed(2)+'" width="'+(bw-1.2).toFixed(2)+'" height="'+h.toFixed(2)+'" fill="var(--line)"/>';
      if(oth[i])s+='<rect x="'+(i*bw+.6).toFixed(2)+'" y="'+(38-ho).toFixed(2)+'" width="'+(bw-1.2).toFixed(2)+'" height="'+ho.toFixed(2)+'" fill="var(--acc)" fill-opacity="'+(inR?.85:.25)+'"/>'}
    c.querySelector('.sc2-hist').innerHTML=s;
    c.querySelector('[data-r=miss]').textContent=d.n+' mit Wert'+(miss&&(b[0]!=null||b[1]!=null)?' · '+miss+' ohne Wert fallen heraus':'')})}

  /* --- Kategorien --- */
  function drawCats(){CATS.forEach(([k])=>{const box=el.querySelector('[data-cat='+k+']'),cnt=new Map();ROWS.forEach(r=>{if(!passAll(r,null,k))return;const v=k==='sig'?(r.sig||'–'):r[k];cnt.set(v,(cnt.get(v)||0)+1)});
    box.innerHTML=catVals(k).map(v=>{const n=cnt.get(v)||0,on=st[k].includes(v);return '<button type="button" class="sc2-tg'+(n||on?'':' sc2-z')+'" data-c="'+k+'" data-v="'+esc(v)+'" aria-pressed="'+on+'">'+esc(k==='sig'?SIGL[v]||v:v)+'<span>'+n+'</span></button>'}).join('')+
      (st[k].length?'<button type="button" class="sc2-btn sc2-x" data-cclr="'+k+'" title="Auswahl aufheben">'+ic('x')+'alle</button>':'')})}

  /* --- Ergebnis --- */
  function res(){return ROWS.filter(r=>passAll(r,null,null))}
  function cols(){const a=activeF();let c=a.length?a.slice():['r1m','r3m','d200','rsi','mcap','kgv'];if(st.sort&&MK[st.sort.k]&&!c.includes(st.sort.k))c.push(st.sort.k);return c.slice(0,10)}
  let showAll=false;
  function drawTable(R){const C=cols(),sk=st.sort.k,sd=st.sort.d;
    const key=r=>sk==='t'?r.t:sk==='sek'?r.sek:sk==='sig'?(r.sig||''):r.v[sk];
    R=R.slice().sort((a,b)=>{const x=key(a),y=key(b);if(x==null&&y==null)return 0;if(x==null)return 1;if(y==null)return -1;return (typeof x==='string'?x.localeCompare(y,'de'):x-y)*sd});
    const lim=showAll?R.length:Math.min(R.length,150);
    const th=(k,l,cl)=>'<th data-s="'+k+'"'+(cl?' class="'+cl+'"':'')+(sk===k?' aria-sort="'+(sd<0?'descending':'ascending')+'"':'')+' title="sortieren">'+l+(sk===k?ic(sd<0?'arrow-down':'arrow-up'):'')+'</th>';
    const td=(m,v)=>{if(!ok(v))return '<td class="sc2-na">–</td>';const cl=m.s?(v>0?'sc2-up':v<0?'sc2-dn':''):'';return '<td'+(cl?' class="'+cl+'"':'')+'>'+fv(m,v,!!m.s)+'</td>'};
    const sig=r=>r.sig?'<span class="'+(r.sig==='LONG'?'sc2-up':r.sig==='SHORT'?'sc2-dn':'sc2-na')+'">'+SIGL[r.sig]+'</span>'+(r.sigSt==='gesperrt'?' <span class="sc2-na" title="Signal gesperrt (z. B. Zahlen in der Haltedauer)">gesperrt</span>':''):'<span class="sc2-na">–</span>';
    $('[data-r=res]').innerHTML=R.length?'<div class="sc2-tw"><table class="sc2-t"><thead><tr>'+th('t','Wert')+th('sek','Sektor','sc2-l')+th('sig','Signal','sc2-l')+C.map(k=>th(k,esc(short(MK[k])))).join('')+'</tr></thead><tbody>'+
      R.slice(0,lim).map(r=>'<tr><td><a href="#wert/'+encodeURIComponent(r.t)+'">'+esc(r.t)+'</a><span class="sc2-nm">'+esc(String(r.n).slice(0,24))+'</span></td><td class="sc2-l">'+esc(r.sek)+'</td><td class="sc2-l">'+sig(r)+'</td>'+C.map(k=>td(MK[k],r.v[k])).join('')+'</tr>').join('')+
      '</tbody></table></div>'+(R.length>lim?'<div class="sc2-more"><button type="button" class="sc2-btn" data-act="all">alle '+R.length+' zeigen</button></div>':'')
      :'<p class="sc2-note" style="padding:18px 0">Kein Wert erfüllt alle Filter. Einen Regler lockern oder eine Voreinstellung zurücksetzen.</p>'}
  function short(m){const S={r1w:'1 W',r1m:'1 M',r3m:'3 M',r6m:'6 M',r12m:'12 M',rs3m:'RS 3 M',d50:'ggü. 50 T',d200:'ggü. 200 T',hoch:'vom Hoch',tief:'über Tief',rsi:'RSI',vola:'Vola 20 T',atr:'ATR',liq:'Umsatz/Tag',volr:'Vol.-Verh.',tv:'Trend',radar:'Radar',mcap:'Börsenwert',kgv:'KGV erw.',kgvt:'KGV 12 M',eve:'EV/EBITDA',evu:'EV/Umsatz',div:'Dividende',beta:'Beta',epsw:'EPS-Wachst.',kauf:'Kaufquote',anz:'Analysten',serie:'Überr. i. F.',ums:'Umsatz VJ',opm:'Op.-Marge',nm:'Nettomarge',fcf:'FCF-Marge',akt:'Aktien VJ',ter:'Zahlen in',ik:'Insider-K.'};return S[m.k]||m.l}

  /* --- Streudiagramm --- */
  let SP=[];
  function axisOpts(sel){const gs=[...new Set(M.map(m=>m.g))];return gs.map(g=>'<optgroup label="'+esc(g)+'">'+M.filter(m=>m.g===g&&DOM[m.k]).map(m=>'<option value="'+m.k+'"'+(m.k===sel?' selected':'')+'>'+esc(m.l)+'</option>').join('')+'</optgroup>').join('')}
  function drawScatter(R){const mx=MK[st.sx],my=MK[st.sy],box=$('[data-r=res]');
    const W=Math.max(300,Math.min(1100,(box.clientWidth||el.clientWidth||800))),nar=W<520,H=nar?Math.round(W*1.0):Math.round(Math.min(520,W*.55)),L=nar?44:58,Rm=14,T=12,B=nar?34:38;
    const pass=new Set(R.map(r=>r.t));
    const pts=ROWS.filter(r=>ok(r.v[mx.k])&&ok(r.v[my.k])&&ok(tr(mx,r.v[mx.k]))&&ok(tr(my,r.v[my.k])));
    const ax=(m)=>{const a=pts.map(r=>tr(m,r.v[m.k])).sort((x,y)=>x-y);let lo=quant(a,.02),hi=quant(a,.98);if(!a.length){lo=0;hi=1}if(hi-lo<1e-9){hi=lo+1}const pad=(hi-lo)*.04;return [lo-pad,hi+pad]};
    const [x0,x1]=ax(mx),[y0,y1]=ax(my);
    const X=v=>L+(Math.max(x0,Math.min(x1,tr(mx,v)))-x0)/(x1-x0)*(W-L-Rm),Y=v=>T+(1-(Math.max(y0,Math.min(y1,tr(my,v)))-y0)/(y1-y0))*(H-T-B);
    const ticks=(m,a,b)=>{if(m.log){const r=[];for(let e=Math.floor(a);e<=Math.ceil(b);e++)[1,3].forEach(f=>{const v=Math.log10(f)+e;if(v>=a&&v<=b)r.push(Math.pow(10,v))});return r}
      const s=niceStep((b-a)/(nar?4:6)),r=[];for(let v=Math.ceil(a/s)*s;v<=b+1e-9;v+=s)r.push(Math.abs(v)<s*1e-6?0:+v.toFixed(10));return r};
    let g='';
    ticks(mx,x0,x1).forEach(v=>{const x=X(v);g+='<line x1="'+x.toFixed(1)+'" x2="'+x.toFixed(1)+'" y1="'+T+'" y2="'+(H-B)+'" stroke="var(--line)"/><text x="'+x.toFixed(1)+'" y="'+(H-B+15)+'" text-anchor="middle">'+esc(fv(mx,v))+'</text>'});
    ticks(my,y0,y1).forEach(v=>{const y=Y(v);g+='<line x1="'+L+'" x2="'+(W-Rm)+'" y1="'+y.toFixed(1)+'" y2="'+y.toFixed(1)+'" stroke="var(--line)"/><text x="'+(L-6)+'" y="'+(y+4).toFixed(1)+'" text-anchor="end">'+esc(fv(my,v))+'</text>'});
    if(!mx.log&&0>x0&&0<x1)g+='<line x1="'+X(0).toFixed(1)+'" x2="'+X(0).toFixed(1)+'" y1="'+T+'" y2="'+(H-B)+'" stroke="var(--mut)" stroke-opacity=".6"/>';
    if(!my.log&&0>y0&&0<y1)g+='<line x1="'+L+'" x2="'+(W-Rm)+'" y1="'+Y(0).toFixed(1)+'" y2="'+Y(0).toFixed(1)+'" stroke="var(--mut)" stroke-opacity=".6"/>';
    g+='<text x="'+(W-Rm)+'" y="'+(H-4)+'" text-anchor="end" style="fill:var(--ink)">'+esc(mx.l)+' →</text>';
    g+='<text x="'+(L+4)+'" y="'+(T+11)+'" style="fill:var(--ink)">↑ '+esc(my.l)+'</text>';
    SP=pts.map(r=>({r,x:X(r.v[mx.k]),y:Y(r.v[my.k]),on:pass.has(r.t),clip:tr(mx,r.v[mx.k])<x0||tr(mx,r.v[mx.k])>x1||tr(my,r.v[my.k])<y0||tr(my,r.v[my.k])>y1}));
    const off=SP.filter(p=>!p.on).map(p=>'<circle cx="'+p.x.toFixed(1)+'" cy="'+p.y.toFixed(1)+'" r="3" fill="var(--mut)" fill-opacity=".22"/>').join('');
    const onp=SP.filter(p=>p.on).map(p=>p.clip?'<rect x="'+(p.x-3.5).toFixed(1)+'" y="'+(p.y-3.5).toFixed(1)+'" width="7" height="7" fill="none" stroke="var(--acc)" stroke-width="1.5"/>':'<circle cx="'+p.x.toFixed(1)+'" cy="'+p.y.toFixed(1)+'" r="4.2" fill="var(--acc)" fill-opacity=".8" stroke="var(--pan)" stroke-width="1"/>').join('');
    const lab=R.length<=24?SP.filter(p=>p.on).map(p=>'<text x="'+(p.x>W-70?p.x-6:p.x+6).toFixed(1)+'" y="'+(p.y-5).toFixed(1)+'"'+(p.x>W-70?' text-anchor="end"':'')+' style="fill:var(--ink);font-size:10.5px">'+esc(p.r.t)+'</text>').join(''):'';
    box.innerHTML='<div class="sc2-axes"><label>X <select class="sc2-sel" data-ax="sx">'+axisOpts(st.sx)+'</select></label><label>Y <select class="sc2-sel" data-ax="sy">'+axisOpts(st.sy)+'</select></label>'+
      '<button type="button" class="sc2-btn" data-act="swap" title="Achsen tauschen">'+ic('arrow-up-down')+'tauschen</button><span>'+SP.filter(p=>p.on).length+' Treffer mit beiden Werten · grau = herausgefiltert · Quadrat = außerhalb des Ausschnitts (2.–98. Perzentil) · Klick öffnet den Wert</span></div>'+
      '<div class="sc2-scw"><svg class="sc2-sc" data-r="sc" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Streudiagramm '+esc(mx.l)+' gegen '+esc(my.l)+'">'+g+off+onp+lab+'<circle data-r="hl" r="7" fill="none" stroke="var(--ink)" stroke-width="1.5" style="display:none"/></svg></div>'}
  function nearest(ev){const svg=$('[data-r=sc]');if(!svg)return null;const bb=svg.getBoundingClientRect(),vb=svg.viewBox.baseVal,sx=vb.width/bb.width,x=(ev.clientX-bb.left)*sx,y=(ev.clientY-bb.top)*sx;
    let best=null,bd=(14*sx)*(14*sx);SP.forEach(p=>{const d=(p.x-x)*(p.x-x)+(p.y-y)*(p.y-y);const w=p.on?d:d*2.5;if(w<bd){bd=w;best=p}});return best}

  /* --- Gesamt-Update --- */
  let raf=0;
  function update(full){cancelAnimationFrame(raf);raf=requestAnimationFrame(()=>{
    const R=res();$('[data-r=cnt]').innerHTML=R.length+'<small>von '+ROWS.length+' Werten</small>';
    const a=activeF().length+st.sek.length+st.reg.length+st.sig.length+st.kl.length+(st.scal?1:0)+(st.q?1:0);
    $('[data-r=cnt2]').textContent=a?a+' Bedingung'+(a===1?'':'en')+' aktiv'+(st.pre?' · '+st.pre:''):'keine Filter aktiv';
    el.querySelectorAll('[data-pre]').forEach(b=>b.setAttribute('aria-pressed',String(PRE[+b.dataset.pre].n===st.pre.replace(/ \(angepasst\)$/,''))));
    syncCards();drawHist();drawCats();
    el.querySelectorAll('[data-ans]').forEach(b=>b.setAttribute('aria-selected',String(b.dataset.ans===st.ans)));
    if(st.ans==='sc')drawScatter(R);else drawTable(R);
    save()})}
  function touched(){if(st.pre&&!/angepasst/.test(st.pre))st.pre+=' (angepasst)'}

  /* --- Ereignisse --- */
  on(el,'input',e=>{const t=e.target;
    if(t.matches('.sc2-rng input')){const c=t.closest('.sc2-card'),k=c.dataset.k,m=MK[k],i=+t.dataset.h,ins=c.querySelectorAll('.sc2-rng input');
      let p=+t.value;const o=+ins[1-i].value;if(i===0&&p>o){p=o;t.value=p}if(i===1&&p<o){p=o;t.value=p}
      st.f[k][i]=pos2val(m,p);touched();update();return}
    if(t.dataset.r==='q'){st.q=t.value.trim();update();return}});
  on(el,'change',e=>{const t=e.target;
    if(t.matches('.sc2-mm input')){const c=t.closest('.sc2-card'),k=c.dataset.k,m=MK[k],i=+t.dataset.i,v=parseDe(t.value);
      st.f[k][i]=v==null?null:v/unitMul(m);const b=st.f[k];if(b[0]!=null&&b[1]!=null&&b[0]>b[1])st.f[k]=[b[1],b[0]];touched();t.blur();update();return}
    if(t.dataset.r==='scal'){st.scal=t.checked;touched();update();return}
    if(t.dataset.r==='add'&&t.value){st.f[t.value]=[null,null];drawCards();update();const c=el.querySelector('.sc2-card[data-k="'+t.value+'"] input[type=range]');if(c)c.focus();return}
    if(t.dataset.ax){st[t.dataset.ax]=t.value;update();return}});
  on(el,'keydown',e=>{if(e.key==='Enter'&&e.target.matches('.sc2-mm input'))e.target.blur()});
  on(el,'click',e=>{const t=e.target.closest('button,th');if(!t||!el.contains(t))return;
    if(t.dataset.pre!=null){const p=PRE[+t.dataset.pre];st.f={};Object.keys(p.f).forEach(k=>st.f[k]=p.f[k].slice());st.sig=(p.sig||[]).slice();st.sek=[];st.reg=[];st.kl=[];st.q='';$('[data-r=q]').value='';st.pre=p.n;
      if(!st.sort||!st.f[st.sort.k])st.sort={k:Object.keys(p.f)[0],d:-1};drawCards();update();return}
    if(t.dataset.act==='reset'){st=JSON.parse(JSON.stringify(DEF));$('[data-r=q]').value='';$('[data-r=scal]').checked=false;showAll=false;drawCards();update();return}
    if(t.dataset.act==='all'){showAll=true;update();return}
    if(t.dataset.act==='swap'){const x=st.sx;st.sx=st.sy;st.sy=x;update();return}
    if(t.dataset.del){delete st.f[t.dataset.del];touched();drawCards();update();return}
    if(t.dataset.c){const k=t.dataset.c,v=t.dataset.v,a=st[k],i=a.indexOf(v);if(i<0)a.push(v);else a.splice(i,1);touched();update();return}
    if(t.dataset.cclr){st[t.dataset.cclr]=[];touched();update();return}
    if(t.dataset.ans){st.ans=t.dataset.ans;update();return}
    if(t.dataset.s){const k=t.dataset.s;st.sort=st.sort.k===k?{k,d:-st.sort.d}:{k,d:(k==='t'||k==='sek'||k==='sig')?1:-1};update();return}});
  on(el,'pointermove',e=>{if(!e.target.closest||!e.target.closest('[data-r=sc]')){if(tip.style.display!=='none'){tip.style.display='none';const h=$('[data-r=hl]');if(h)h.style.display='none'}return}
    const p=nearest(e),h=$('[data-r=hl]');if(!p){tip.style.display='none';h.style.display='none';el.querySelector('[data-r=sc]').style.cursor='default';return}
    h.setAttribute('cx',p.x);h.setAttribute('cy',p.y);h.style.display='';el.querySelector('[data-r=sc]').style.cursor='pointer';
    const mx=MK[st.sx],my=MK[st.sy],r=p.r;
    tip.innerHTML='<b>'+esc(r.t)+'</b> '+esc(r.n)+'<br><span class="sc2-mut">'+esc(r.sek)+' · '+esc(r.reg)+(p.on?'':' · herausgefiltert')+'</span><br>'+esc(mx.l)+': <b>'+fv(mx,r.v[mx.k],!!mx.s)+'</b><br>'+esc(my.l)+': <b>'+fv(my,r.v[my.k],!!my.s)+'</b>';
    tip.style.display='block';const tw=tip.offsetWidth,th=tip.offsetHeight;let lx=e.clientX+14,ly=e.clientY+14;if(lx+tw>innerWidth-8)lx=e.clientX-tw-14;if(ly+th>innerHeight-8)ly=e.clientY-th-14;tip.style.left=Math.max(4,lx)+'px';tip.style.top=Math.max(4,ly)+'px'});
  on(el,'pointerleave',()=>{tip.style.display='none'});
  on(window,'scroll',()=>{tip.style.display='none'},{passive:true});
  on(el,'click',e=>{if(!e.target.closest||!e.target.closest('[data-r=sc]'))return;const p=nearest(e);if(p){tip.style.display='none';location.hash='#wert/'+encodeURIComponent(p.r.t)}});
  if(window.ResizeObserver){let lw=0;const ro=new ResizeObserver(()=>{const w=el.clientWidth;if(st.ans==='sc'&&Math.abs(w-lw)>20){lw=w;update()}});ro.observe(el);ac.signal.addEventListener('abort',()=>ro.disconnect())}

  $('[data-r=note]').innerHTML='Quellen: Kurskennzahlen aus <code>quant.radar</code> (Yahoo-Tagesschluss, Stand '+esc(((window.D.quant.radar||[])[0]||{}).datum||'–')+'), Bewertung und Analysten aus <code>quant.finnhub</code> (überwiegend US-Werte), Quartalszahlen aus <code>quant.fundamentals</code> (SEC XBRL, nur US-Meldepflichtige), Signale aus <code>quant.signale</code>, Region und Scalable aus <code>quant.instrumente</code>, Termine aus <code>quant.termine</code>. '+
    'Börsenwert in Mio. der Finnhub-Notierungswährung (meist USD). Daten-Stand '+esc(STAND)+'. Ein Treffer ist keine Empfehlung – Vorwärtstest, keine Anlageberatung.';
  drawCards();update();
}

(window.deskMods=window.deskMods||{})['screener']={titel:'Screener',kurz:'Universum mit Doppel-Reglern, Verteilungen und Streudiagramm filtern',icon:'sliders-horizontal',render};
})();
