/* Was wäre, wenn … (Modul, 19.12.2026)
   Szenario-Rechnung für das Papierdepot und eine eigene Liste: Gesamtmarkt (S&P 500 über SPY) per Beta, Sektor-Schock,
   Dollar-Bewegung. Beta aus den Kursdateien des Desks geschätzt (Tagesrenditen gegen SPY, letzte 250 gemeinsame Tage).
   Historische Probe: schlechteste 5- und 20-Tage-Phase von SPY im verfügbaren Zeitraum mit den heutigen Gewichten.
   Lineares Modell, Näherung, keine Prognose. Daten: window.D (quant.papier, universe, quant.welt) und kurse/<T>.json. */
(function () {
  'use strict';
  var LS = 'desk-szenario', IDX = 'SPY', NB = 250;

  var CSS = [
    '.sz{color:var(--ink);font-family:var(--ff);font-size:14.5px;line-height:1.5}',
    '.sz *{box-sizing:border-box}',
    '.sz .sz-head{display:flex;align-items:baseline;gap:4px 12px;flex-wrap:wrap;margin:0 0 14px}',
    '.sz .sz-head h3{font-family:var(--fd);font-size:20px;line-height:1.25;font-weight:600;margin:0;display:flex;align-items:center;gap:8px;text-transform:none;letter-spacing:-.01em;color:var(--ink)}',
    '.sz .sz-head h3 .ic{width:18px;height:18px;color:var(--acc)}',
    '.sz-sub{color:var(--mut);font-size:13.5px;margin:0}',
    '.sz-grid{display:grid;grid-template-columns:minmax(290px,360px) minmax(0,1fr);grid-template-rows:auto 1fr;grid-template-areas:"g o" "s o";gap:12px 16px;align-items:start}',
    '.sz-g{grid-area:g}.sz-s{grid-area:s}.sz-o2{grid-area:o;min-width:0}',
    '@media (max-width:860px){.sz-grid{grid-template-columns:minmax(0,1fr);grid-template-rows:none;grid-template-areas:"s" "o" "g"}}',
    'html[data-skin=term] .sz{font-family:var(--mono);font-size:13px}html[data-skin=term] .sz .sz-head h3,html[data-skin=term] .sz-bt,html[data-skin=term] .sz-fig .v,html[data-skin=term] .sz-pc h4,html[data-skin=term] .sz-h{font-family:var(--mono)}',
    '.sz-box{border:1px solid var(--line);border-radius:var(--r2);background:var(--pan);padding:14px}',
    
    '.sz-bt{font-family:var(--fd);font-size:14px;font-weight:600;margin:0 0 10px;display:flex;align-items:center;gap:8px;justify-content:space-between;flex-wrap:wrap}',
    '.sz-bt small{font-family:inherit;font-weight:400;color:var(--mut);font-size:12.5px}',
    '.sz-lbl{display:block;font-size:12.5px;color:var(--mut);margin:0 0 4px}',
    '.sz .sz-inp{width:100%;min-height:34px;height:34px;padding:0 9px;border:1px solid var(--line);border-radius:var(--r2);background:var(--pan2);color:var(--ink);font:inherit;font-size:14px;font-variant-numeric:tabular-nums;flex:none;max-width:none;margin:0}',
    '.sz .sz-inp:focus{outline:none;border-color:var(--acc)}',
    '.sz select.sz-inp{padding:0 6px;cursor:pointer}',
    '.sz button:focus-visible,.sz input:focus-visible{outline:2px solid var(--acc);outline-offset:1px}',
    '.sz-chk{display:flex;align-items:center;gap:8px;font-size:14px;margin:0 0 6px;cursor:pointer}',
    '.sz .sz-chk input{width:16px;height:16px;min-height:0;margin:0;padding:0;accent-color:var(--acc);flex:none}',
    '.sz-chk span{color:var(--mut);font-size:12.5px}',
    '.sz-add{display:grid;grid-template-columns:minmax(0,1fr) 76px auto;gap:6px;margin-top:8px;position:relative}',
    '.sz-btn{all:unset;box-sizing:border-box;cursor:pointer;border:1px solid var(--line);border-radius:var(--r2);padding:0 11px;min-height:34px;display:inline-flex;align-items:center;gap:6px;font-size:13.5px;color:var(--ink);background:var(--pan)}',
    '.sz-btn:hover{background:var(--pan2)}',
    '.sz-btn .ic{width:14px;height:14px}',
    '.sz-sug{position:absolute;left:0;right:0;top:100%;z-index:30;margin-top:2px;background:var(--pan);border:1px solid var(--line);border-radius:var(--r2);max-height:260px;overflow:auto;display:none}',
    '.sz-sug.on{display:block}',
    '.sz-sug div{display:flex;gap:10px;align-items:baseline;padding:7px 10px;cursor:pointer;border-bottom:1px solid var(--line)}',
    '.sz-sug div:last-child{border-bottom:0}',
    '.sz-sug div.act,.sz-sug div:hover{background:var(--pan2)}',
    '.sz-sug b{font-weight:600;min-width:64px}',
    '.sz-sug span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}',
    '.sz-sug em{font-style:normal;color:var(--mut);font-size:12px;white-space:nowrap}',
    '.sz-list{margin:8px 0 0;padding:0;list-style:none}',
    '.sz-list li{display:flex;align-items:center;gap:8px;padding:5px 0;border-top:1px solid var(--line);font-size:13.5px}',
    '.sz-list li b{font-weight:600;min-width:60px}',
    '.sz-list li span{flex:1;min-width:0;color:var(--mut);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}',
    '.sz-x{all:unset;cursor:pointer;color:var(--mut);display:inline-flex;padding:3px}',
    '.sz-x:hover{color:var(--brick)}',
    '.sz-x .ic{width:14px;height:14px}',
    '.sz-sl{margin:0 0 14px}',
    '.sz-sl:last-child{margin-bottom:0}',
    '.sz-sl .sz-sh{display:flex;justify-content:space-between;gap:8px;font-size:13px}',
    '.sz-sl .sz-sh b{font-weight:600;font-variant-numeric:tabular-nums}',
    '.sz .sz-sl input[type=range]{width:100%;margin:4px 0 0;accent-color:var(--acc);min-height:22px;padding:0;border:0;background:transparent}',
    '.sz-ends{display:flex;justify-content:space-between;font-size:11.5px;color:var(--mut);font-variant-numeric:tabular-nums}',
    '.sz-pre{display:flex;flex-wrap:wrap;gap:6px;margin-top:4px}',
    '.sz-pre .sz-btn{min-height:30px;font-size:13px;padding:0 9px}',
    '.sz-figs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));border:1px solid var(--line);border-radius:var(--r2);overflow:hidden;background:var(--pan)}',
    '.sz-fig{padding:11px 13px;border-right:1px solid var(--line);min-width:0}',
    '.sz-fig:last-child{border-right:0}',
    '.sz-fig .k{font-size:12.5px;color:var(--mut)}',
    '.sz-fig .v{font-family:var(--fd);font-size:24px;font-weight:600;line-height:1.25;font-variant-numeric:tabular-nums;white-space:nowrap}',
    '.sz-fig .s{font-size:12.5px;color:var(--mut);font-variant-numeric:tabular-nums}',
    '@media (max-width:560px){.sz-figs{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}.sz-fig:nth-child(2){border-right:0}.sz-fig:nth-child(3){grid-column:1/-1;border-top:1px solid var(--line)}.sz-fig .v{font-size:20px}}',
    '.sz-up{color:var(--moss)}.sz-dn{color:var(--brick)}',
    '.sz-bars{margin-top:12px;border:1px solid var(--line);border-radius:var(--r2);background:var(--pan);padding:12px 14px}',
    '.sz-bar{display:grid;grid-template-columns:76px minmax(0,1fr) 96px;gap:10px;align-items:center;font-size:13px;padding:3px 0;font-variant-numeric:tabular-nums}',
    '.sz-bar .t{font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}',
    '.sz-bar .v{text-align:right;white-space:nowrap}',
    '.sz-track{position:relative;height:14px}',
    '.sz-track::before{content:"";position:absolute;left:50%;top:-3px;bottom:-3px;border-left:1px solid var(--mut);opacity:.5}',
    '.sz-track i{position:absolute;top:2px;height:10px;border-radius:1px}',
    '.sz-cap{display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;font-size:12.5px;color:var(--mut);margin:0 0 8px}',
    '.sz-tw{overflow-x:auto;margin-top:12px;border:1px solid var(--line);border-radius:var(--r2);background:var(--pan)}',
    '.sz-tab{width:100%;border-collapse:collapse;font-size:13.5px;font-variant-numeric:tabular-nums}',
    '.sz-tab th,.sz-tab td{padding:7px 10px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}',
    '.sz-tab th{font-weight:400;color:var(--mut);font-size:12.5px;background:var(--pan2)}',
    '.sz-tab th:first-child,.sz-tab td:first-child{text-align:left}',
    '.sz-tab td small{color:var(--mut);font-size:12px;display:block;max-width:180px;overflow:hidden;text-overflow:ellipsis}',
    '.sz-tab tfoot td{font-weight:600;border-bottom:0;border-top:1px solid var(--line)}',
    '.sz-tab tbody tr:last-child td{border-bottom:0}',
    '@media (max-width:560px){.sz-tab .sz-o{display:none}.sz-tab th,.sz-tab td{padding:7px 7px}}',
    '.sz-probe{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-top:12px}',
    '@media (max-width:700px){.sz-probe{grid-template-columns:minmax(0,1fr)}}',
    '.sz-pc{border:1px solid var(--line);border-radius:var(--r2);background:var(--pan);padding:12px 14px}',
    '.sz-pc h4{font-family:var(--fd);font-size:14px;font-weight:600;margin:0 0 2px;text-transform:none;letter-spacing:0;color:var(--ink)}',
    '.sz-pc .d{font-size:12.5px;color:var(--mut);margin:0 0 8px}',
    '.sz-pc dl{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 12px;margin:0 0 10px;font-size:13.5px;font-variant-numeric:tabular-nums}',
    '.sz-pc dt{color:var(--mut)}.sz-pc dd{margin:0;text-align:right;font-weight:600}',
    '.sz-spark{margin-top:12px;border:1px solid var(--line);border-radius:var(--r2);background:var(--pan);padding:10px 12px 6px}',
    '.sz-spark svg{display:block;width:100%;height:auto}',
    '.sz-h{font-family:var(--fd);font-size:16px;font-weight:600;margin:22px 0 0;text-transform:none;letter-spacing:-.01em;color:var(--ink)}',
    '.sz-note{font-size:12.5px;color:var(--mut);margin:12px 0 0}',
    '.sz-msg{display:flex;gap:8px;align-items:flex-start;border:1px solid var(--line);border-left:3px solid var(--ochre);border-radius:var(--r2);padding:8px 11px;margin:12px 0 0;font-size:13.5px;background:var(--pan)}',
    '.sz-msg .ic{width:16px;height:16px;flex:none;margin-top:2px;color:var(--ochre)}',
    '.sz-empty{color:var(--mut);font-size:13.5px;padding:24px 0;text-align:center}'
  ].join('\n');

  /* ---------- Helfer ---------- */
  var NFC = {};
  function nf(d) { return NFC[d] || (NFC[d] = new Intl.NumberFormat('de-DE', { minimumFractionDigits: d, maximumFractionDigits: d })); }
  function f(x, d) { return x == null || !isFinite(x) ? '–' : nf(d == null ? 2 : d).format(x).replace(/^-/, '−'); }
  function sg(x, d, suf) { if (x == null || !isFinite(x)) return '–'; var r = nf(d).format(Math.abs(x)); return (Math.round(x * Math.pow(10, d)) === 0 ? '±' : x > 0 ? '+' : '−') + r + (suf || ''); }
  function spc(x, d) { return x == null || !isFinite(x) ? '–' : sg(x * 100, d == null ? 1 : d, ' %'); }
  function E(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function dd(s) { return s ? s.slice(8, 10) + '.' + s.slice(5, 7) + '.' + s.slice(0, 4) : ''; }
  function ic(n) { return '<svg class="ic" aria-hidden="true"><use href="#i-' + n + '"/></svg>'; }
  function cls(x) { return x > 0.00005 ? 'sz-up' : x < -0.00005 ? 'sz-dn' : ''; }
  function Q() { return (window.D && window.D.quant) || {}; }
  function parseDe(s) { s = String(s == null ? '' : s).trim().replace(/\s/g, ''); if (!s) return null; if (s.indexOf(',') >= 0) s = s.replace(/\./g, '').replace(',', '.'); var v = Number(s); return isFinite(v) ? v : null; }

  var KC = window.__deskKC || (window.__deskKC = {});
  function kurse(t) {
    if (KC[t]) return Promise.resolve(KC[t]);
    var p = (typeof window.kurseLaden === 'function') ? window.kurseLaden(t).catch(function () { return null; }) : Promise.resolve(null);
    return p.then(function (k) {
      if (k && k.length) return (KC[t] = k);
      return fetch('kurse/' + encodeURIComponent(t) + '.json').then(function (r) { return r.ok ? r.json() : null; })
        .then(function (k2) { if (k2 && k2.length) KC[t] = k2; return k2 || null; });
    }).catch(function () { return null; });
  }

  function fxRow(sym) {
    var G = Q().welt || [];
    for (var i = 0; i < G.length; i++) { var Z = G[i].zeilen || []; for (var j = 0; j < Z.length; j++) if (Z[j].symbol === sym && Z[j].letzter) return Z[j]; }
    return null;
  }
  /* Einheiten der Währung je 1 € – nur aus den Daten (quant.welt, Yahoo); GBp und CHF über Kreuzkurse */
  function fxRate(w) {
    if (!w || w === 'EUR') return { rate: 1 };
    var eu = fxRow('EURUSD=X'); if (!eu) return null;
    if (w === 'USD') return { rate: eu.letzter, datum: eu.datum };
    if (w === 'GBp' || w === 'GBP') { var g = fxRow('GBPUSD=X'); return g ? { rate: eu.letzter / g.letzter * (w === 'GBp' ? 100 : 1), datum: g.datum < eu.datum ? g.datum : eu.datum, kreuz: true } : null; }
    if (w === 'CHF') { var c = fxRow('USDCHF=X'); return c ? { rate: eu.letzter * c.letzter, datum: c.datum < eu.datum ? c.datum : eu.datum, kreuz: true } : null; }
    return null;
  }

  /* Beta = Kov(r_i, r_m) / Var(r_m) aus einfachen Tagesrenditen über gemeinsame Handelstage */
  function betaEst(K, M) {
    var mm = {}; M.forEach(function (r) { if (r[1] != null) mm[r[0]] = r[1]; });
    var c = K.filter(function (r) { return r[1] != null && mm[r[0]] != null; }).slice(-(NB + 1));
    if (c.length < 61) return null;
    var xs = [], ys = [];
    for (var i = 1; i < c.length; i++) { xs.push(mm[c[i][0]] / mm[c[i - 1][0]] - 1); ys.push(c[i][1] / c[i - 1][1] - 1); }
    var n = xs.length, mx = 0, my = 0; for (var j = 0; j < n; j++) { mx += xs[j]; my += ys[j]; } mx /= n; my /= n;
    var sxy = 0, sxx = 0, syy = 0; for (var k = 0; k < n; k++) { var a = xs[k] - mx, b = ys[k] - my; sxy += a * b; sxx += a * a; syy += b * b; }
    if (!sxx) return null;
    return { b: sxy / sxx, r: syy ? sxy / Math.sqrt(sxx * syy) : null, n: n, von: c[0][0], bis: c[c.length - 1][0] };
  }
  function closeAt(K, d) { /* letzter Schluss am oder vor Datum d */
    var lo = 0, hi = K.length - 1, ans = null;
    while (lo <= hi) { var m = (lo + hi) >> 1; if (K[m][0] <= d) { ans = m; lo = m + 1; } else hi = m - 1; }
    while (ans != null && ans >= 0 && K[ans][1] == null) ans--;
    return ans != null && ans >= 0 ? K[ans] : null;
  }
  function worst(M, w) {
    var best = null;
    for (var i = w; i < M.length; i++) { if (M[i][1] == null || M[i - w][1] == null) continue; var r = M[i][1] / M[i - w][1] - 1; if (!best || r < best.r) best = { r: r, i0: i - w, i1: i, von: M[i - w][0], bis: M[i][0] }; }
    return best;
  }

  function universe() {
    var D = window.D || {}, U = (D.universe || []).slice(), seen = {};
    U.forEach(function (u) { seen[u.ticker] = 1; });
    (Q().instrumente || []).forEach(function (i) { if (!seen[i.ticker]) { seen[i.ticker] = 1; U.push({ ticker: i.ticker, name: i.name, sector: i.branche, waehrung: i.waehrung, isin: i.isin }); } });
    return U;
  }

  function loadState() {
    var s = {}; try { s = JSON.parse(localStorage.getItem(LS) || '{}') || {}; } catch (e) { s = {}; }
    return {
      papier: s.papier !== false, eigene: s.eigene !== false,
      liste: Array.isArray(s.liste) ? s.liste.filter(function (x) { return x && x.tk && x.n > 0; }) : [],
      m: isFinite(s.m) ? s.m : 0, s: isFinite(s.s) ? s.s : 0, sek: s.sek || null, d: isFinite(s.d) ? s.d : 0
    };
  }
  function injectCss() {
    if (document.getElementById('mod-szenario-css')) return;
    var st = document.createElement('style'); st.id = 'mod-szenario-css'; st.textContent = CSS; document.head.appendChild(st);
  }

  /* ---------- Modul ---------- */
  function render(el) {
    injectCss();
    if (el.__szCleanup) { try { el.__szCleanup(); } catch (e) { } }
    if (!window.D) {
      el.innerHTML = '<div class="sz"><p class="sz-empty">Daten werden geladen …</p></div>';
      var once = function () { window.removeEventListener('desk-data', once); render(el); };
      window.addEventListener('desk-data', once);
      el.__szCleanup = function () { window.removeEventListener('desk-data', once); };
      return;
    }
    var alive = true;
    var S = loadState(), U = universe(), byT = {};
    U.forEach(function (u) { byT[u.ticker] = u; });
    var P = Q().papier || {};
    var offen = (P.positionen || []).filter(function (p) { return p.status === 'offen' && p.stueck > 0; });
    var sektoren = []; U.forEach(function (u) { if (u.sector && sektoren.indexOf(u.sector) < 0) sektoren.push(u.sector); });
    sektoren.sort(function (a, b) { return a.localeCompare(b, 'de'); });
    var eu = fxRow('EURUSD=X');
    var M = null, BETA = {}, rows = [];

    el.innerHTML =
      '<div class="sz">' +
      '<div class="sz-head"><h3>' + ic('target') + 'Was wäre, wenn …</h3><p class="sz-sub">Wie Papierdepot und eigene Liste auf Markt, Sektor und Dollar reagieren würden – lineares Beta-Modell, keine Prognose.</p></div>' +
      '<div class="sz-grid">' +
      '<div class="sz-box sz-g"><div class="sz-bt">Grundlage</div>' +
      '<label class="sz-chk"><input type="checkbox" data-c="papier">Papierdepot <span>' + offen.length + ' offene Position' + (offen.length === 1 ? '' : 'en') + '</span></label>' +
      '<label class="sz-chk"><input type="checkbox" data-c="eigene">Eigene Liste <span data-r="ln"></span></label>' +
      '<div class="sz-add"><input class="sz-inp" data-r="tk" type="text" placeholder="Ticker/Name" autocomplete="off" spellcheck="false" aria-label="Wert für die eigene Liste"><input class="sz-inp" data-r="n" type="text" inputmode="decimal" placeholder="Stück" aria-label="Stückzahl"><button type="button" class="sz-btn" data-a="add" title="Zur Liste hinzufügen">Hinzufügen</button><div class="sz-sug" role="listbox"></div></div>' +
      '<ul class="sz-list" data-r="list"></ul></div>' +
      '<div class="sz-box sz-s"><div class="sz-bt">Szenario<button type="button" class="sz-btn" data-a="reset" style="min-height:28px;font-size:12.5px">' + ic('refresh-cw') + 'Zurücksetzen</button></div>' +
      '<div class="sz-sl"><div class="sz-sh"><label for="sz-m">Gesamtmarkt (S&amp;P 500)</label><b data-r="vm"></b></div><input id="sz-m" type="range" min="-20" max="20" step="0.5" data-s="m"><div class="sz-ends"><span>−20 %</span><span>0</span><span>+20 %</span></div></div>' +
      '<div class="sz-sl"><div class="sz-sh"><label for="sz-sek">Sektor-Schock</label><b data-r="vs"></b></div>' +
      '<select class="sz-inp" id="sz-sek" style="margin-top:4px" aria-label="Sektor"></select>' +
      '<input type="range" min="-30" max="30" step="1" data-s="s" aria-label="Stärke des Sektor-Schocks"><div class="sz-ends"><span>−30 %</span><span>0</span><span>+30 %</span></div></div>' +
      '<div class="sz-sl"><div class="sz-sh"><label for="sz-d">Euro gegen Dollar (EUR/USD)</label><b data-r="vd"></b></div><input id="sz-d" type="range" min="-10" max="10" step="0.5" data-s="d"><div class="sz-ends"><span>−10 %</span><span>0</span><span>+10 %</span></div>' +
      '<p class="sz-note" style="margin-top:4px" data-r="dtxt"></p></div>' +
      '<div class="sz-pre" role="group" aria-label="Vorlagen">' +
      '<button type="button" class="sz-btn" data-p="-10,0,0">Korrektur −10 %</button><button type="button" class="sz-btn" data-p="-20,0,0">Einbruch −20 %</button><button type="button" class="sz-btn" data-p="0,0,5">Euro +5 %</button><button type="button" class="sz-btn" data-p="10,0,0">Rally +10 %</button>' +
      '</div></div>' +
      '<div class="sz-o2">' +
      '<div class="sz-figs" data-r="figs"></div>' +
      '<div data-r="msgs"></div>' +
      '<div class="sz-bars"><div class="sz-cap"><span>Änderung je Position in €</span><span data-r="bcap"></span></div><div data-r="bars"></div></div>' +
      '</div></div>' +
      '<div class="sz-tw"><table class="sz-tab" data-r="tab"></table></div>' +
      '<h4 class="sz-h">Historische Probe</h4>' +
      '<p class="sz-sub" style="margin-top:2px" data-r="pcap"></p>' +
      '<div class="sz-probe" data-r="probe"></div>' +
      '<div class="sz-spark" data-r="spark"></div>' +
      '<p class="sz-note" data-r="note"></p>' +
      '</div>';

    var root = el.querySelector('.sz');
    function R(n) { return root.querySelector('[data-r="' + n + '"]'); }
    var selSek = root.querySelector('#sz-sek');
    function save() { try { localStorage.setItem(LS, JSON.stringify(S)); } catch (e) { } }

    function positions() {
      var L = [];
      if (S.papier) offen.forEach(function (p) { L.push({ tk: p.ticker, n: p.stueck, src: 'Papierdepot', name: p.name || (byT[p.ticker] || {}).name, w: p.waehrung || (byT[p.ticker] || {}).waehrung }); });
      if (S.eigene) S.liste.forEach(function (x, i) { var u = byT[x.tk] || {}; L.push({ tk: x.tk, n: x.n, src: 'Liste', li: i, name: u.name, w: u.waehrung }); });
      L.forEach(function (p) { p.sector = (byT[p.tk] || {}).sector || ''; });
      return L;
    }

    function sectorOptions() {
      var cnt = {}; positions().forEach(function (p) { cnt[p.sector] = (cnt[p.sector] || 0) + 1; });
      if (!S.sek || sektoren.indexOf(S.sek) < 0) { var best = null; sektoren.forEach(function (s) { if (cnt[s] && (!best || cnt[s] > cnt[best])) best = s; }); S.sek = best || sektoren[0]; }
      selSek.innerHTML = sektoren.map(function (s) { return '<option value="' + E(s) + '"' + (s === S.sek ? ' selected' : '') + '>' + E(s) + (cnt[s] ? ' (' + cnt[s] + ')' : '') + '</option>'; }).join('');
    }

    function list() {
      R('ln').textContent = S.liste.length ? S.liste.length + ' Wert' + (S.liste.length === 1 ? '' : 'e') : 'leer';
      R('list').innerHTML = S.liste.map(function (x, i) { var u = byT[x.tk] || {}; return '<li><b>' + E(x.tk) + '</b><span>' + E(u.name || '') + '</span><span style="flex:none;color:var(--ink)" class="num">' + f(x.n, x.n % 1 ? 2 : 0) + ' Stk.</span><button type="button" class="sz-x" data-del="' + i + '" aria-label="' + E(x.tk) + ' entfernen">' + ic('x') + '</button></li>'; }).join('');
      root.querySelectorAll('[data-c]').forEach(function (c) { c.checked = !!S[c.dataset.c]; });
    }

    /* Kurse laden und Beta schätzen; danach rechnen */
    function load() {
      var need = [IDX]; positions().forEach(function (p) { if (need.indexOf(p.tk) < 0) need.push(p.tk); });
      R('figs').innerHTML = '<div class="sz-fig" style="grid-column:1/-1"><div class="s">Kurse werden geladen …</div></div>';
      Promise.all(need.map(function (t) { return kurse(t).then(function (k) { return [t, k]; }); })).then(function (res) {
        if (!alive) return;
        var K = {}; res.forEach(function (r) { K[r[0]] = r[1]; });
        M = K[IDX];
        need.forEach(function (t) { if (!BETA[t] && K[t] && M) BETA[t] = { K: K[t], be: betaEst(K[t], M) }; });
        compute();
      });
    }

    function compute() {
      var L = positions(), miss = [];
      rows = [];
      var m = S.m / 100, s = S.s / 100, d = S.d / 100;
      L.forEach(function (p) {
        var B = BETA[p.tk], K = B && B.K, fx = fxRate(p.w);
        if (!K) { miss.push(p.tk + ' (keine Kursdatei)'); return; }
        if (!fx) { miss.push(p.tk + ' (kein ' + p.w + '-Kurs im Desk)'); return; }
        var last = K[K.length - 1], wert = p.n * last[1] / fx.rate;
        var be = B.be, rm = be ? be.b * m : null;
        var rs = p.sector && p.sector === S.sek ? s : 0;
        var rl = rm == null ? null : Math.max(-1, rm + rs);
        var fxf = p.w === 'USD' ? 1 / (1 + d) : 1;
        var neu = rl == null ? null : wert * (1 + rl) * fxf;
        rows.push({ p: p, K: K, wert: wert, last: last, be: be, rl: rl, rs: rs, fxf: fxf, delta: neu == null ? null : neu - wert, pct: neu == null ? null : neu / wert - 1 });
      });
      paint(miss);
      probe();
      save();
    }

    function paint(miss) {
      var vm = S.m, vs = S.s, vd = S.d;
      R('vm').innerHTML = '<span class="' + cls(vm) + '">' + sg(vm, 1, ' %') + '</span>';
      R('vs').innerHTML = '<span class="' + cls(vs) + '">' + sg(vs, 0, ' %') + '</span>';
      R('vd').innerHTML = '<span>' + sg(vd, 1, ' %') + '</span>';
      R('dtxt').innerHTML = eu ? 'Heute ' + f(eu.letzter, 4) + ' $ je € (' + dd(eu.datum) + ', Yahoo) → im Szenario ' + f(eu.letzter * (1 + vd / 100), 4) + ' $. Plus heißt: Euro stärker, Dollar-Werte verlieren in Euro gerechnet.' : 'Kein EUR/USD-Kurs in den Daten – Dollar-Regler ohne Ausgangswert.';
      root.querySelectorAll('[data-s]').forEach(function (r) { if (document.activeElement !== r) r.value = S[r.dataset.s]; });

      var ok = rows.filter(function (r) { return r.delta != null; });
      var sumW = 0, sumD = 0; rows.forEach(function (r) { sumW += r.wert; }); ok.forEach(function (r) { sumD += r.delta; });
      var okW = 0, dP = 0; ok.forEach(function (r) { okW += r.wert; if (r.p.src === 'Papierdepot') dP += r.delta; });
      var kz = P.kennzahlen || {}, dw = kz.depotwert, dDat = (P.verlauf || []).length ? P.verlauf[P.verlauf.length - 1].datum : '';
      var h = '';
      h += '<div class="sz-fig"><div class="k">Wert heute</div><div class="v">' + f(sumW, 0) + ' €</div><div class="s">' + rows.length + ' Position' + (rows.length === 1 ? '' : 'en') + ', letzter Schluss</div></div>';
      h += '<div class="sz-fig"><div class="k">Änderung im Szenario</div><div class="v ' + cls(sumD) + '">' + sg(sumD, 0, ' €') + '</div><div class="s">' + (okW ? spc(sumD / okW, 2) + ' der Positionen' : '&nbsp;') + '</div></div>';
      h += '<div class="sz-fig"><div class="k">Papierdepot gesamt</div><div class="v ' + (S.papier && dw ? cls(dP) : '') + '">' + (S.papier && dw ? spc(dP / dw, 2) : '–') + '</div><div class="s">' + (S.papier && dw ? 'auf ' + f(dw, 0) + ' € Depotwert (' + dd(dDat) + '), Bargeld unverändert' : 'nur mit Papierdepot') + '</div></div>';
      R('figs').innerHTML = rows.length || miss.length ? h : '<div class="sz-fig" style="grid-column:1/-1"><div class="s">Keine Positionen gewählt. Papierdepot einschalten oder Werte zur eigenen Liste hinzufügen.</div></div>';

      var msg = '';
      if (miss.length) msg += '<div class="sz-msg">' + ic('triangle-alert') + '<div>Nicht berechnet: ' + E(miss.join(', ')) + '.</div></div>';
      var nb = rows.filter(function (r) { return !r.be; });
      if (nb.length) msg += '<div class="sz-msg">' + ic('info') + '<div>Für ' + E(nb.map(function (r) { return r.p.tk; }).join(', ')) + ' reichen die gemeinsamen Handelstage mit SPY nicht für ein Beta (mindestens 60). Diese Positionen fehlen in der Summe.</div></div>';
      R('msgs').innerHTML = msg;

      /* Balken */
      var mx = 0; ok.forEach(function (r) { mx = Math.max(mx, Math.abs(r.delta)); });
      R('bcap').textContent = mx ? 'Skala ± ' + f(mx, 0) + ' €' : '';
      R('bars').innerHTML = ok.length ? ok.slice().sort(function (a, b) { return a.delta - b.delta; }).map(function (r) {
        var w = mx ? Math.abs(r.delta) / mx * 50 : 0, left = r.delta < 0 ? 50 - w : 50;
        return '<div class="sz-bar"><span class="t" title="' + E(r.p.name || '') + '">' + E(r.p.tk) + '</span><span class="sz-track"><i style="left:' + left.toFixed(2) + '%;width:' + Math.max(w, r.delta ? 0.4 : 0).toFixed(2) + '%;background:' + (r.delta < 0 ? 'var(--brick)' : 'var(--moss)') + '"></i></span><span class="v ' + cls(r.delta) + '">' + sg(r.delta, 0, ' €') + '</span></div>';
      }).join('') : '<p class="sz-empty" style="padding:10px 0">Noch nichts zu zeigen.</p>';

      /* Tabelle */
      var t = '<thead><tr><th>Wert</th><th class="sz-o">Quelle</th><th class="sz-o">Sektor</th><th class="sz-o">Stück</th><th>Wert €</th><th title="Tagesrenditen gegen SPY">Beta</th><th class="sz-o">Korr.</th><th>Änderung</th><th>€</th></tr></thead><tbody>';
      t += rows.map(function (r) {
        var be = r.be;
        return '<tr><td>' + E(r.p.tk) + '<small>' + E(r.p.name || '') + '</small></td><td class="sz-o">' + E(r.p.src) + '</td><td class="sz-o">' + E(r.p.sector) + (r.rs ? ' <span class="' + cls(r.rs) + '">' + sg(r.rs * 100, 0, ' %') + '</span>' : '') + '</td><td class="sz-o">' + f(r.p.n, r.p.n % 1 ? 2 : 0) + '</td>' +
          '<td title="' + E(f(r.last[1], 2) + ' ' + (r.p.w || '') + ' am ' + dd(r.last[0])) + '">' + f(r.wert, 0) + '</td>' +
          '<td title="' + (be ? E(be.n + ' Tagesrenditen, ' + dd(be.von) + ' bis ' + dd(be.bis)) : '') + '">' + (be ? f(be.b, 2) : '–') + '</td><td class="sz-o">' + (be && be.r != null ? f(be.r, 2) : '–') + '</td>' +
          '<td class="' + cls(r.pct) + '">' + spc(r.pct, 1) + '</td><td class="' + cls(r.delta) + '">' + sg(r.delta, 0, '') + '</td></tr>';
      }).join('');
      t += '</tbody>';
      if (rows.length) t += '<tfoot><tr><td>Summe</td><td class="sz-o"></td><td class="sz-o"></td><td class="sz-o"></td><td>' + f(sumW, 0) + '</td><td>' + (okW ? f(ok.reduce(function (a, r) { return a + r.be.b * r.wert; }, 0) / okW, 2) : '–') + '</td><td class="sz-o"></td><td class="' + cls(sumD) + '">' + (okW ? spc(sumD / okW, 1) : '–') + '</td><td class="' + cls(sumD) + '">' + sg(sumD, 0, '') + '</td></tr></tfoot>';
      R('tab').innerHTML = t;

      var b0 = rows.filter(function (r) { return r.be; })[0];
      R('note').innerHTML = 'Rechenweg: Änderung in Landeswährung = Beta × Marktbewegung (+ Sektor-Schock 1:1 für Werte des gewählten Sektors); Dollar-Werte zusätzlich mit dem Faktor 1 ÷ (1 + EUR/USD-Änderung). ' +
        'Beta aus einfachen Tagesrenditen gegen SPY (ETF auf den S&amp;P 500)' + (b0 ? ', bis zu ' + NB + ' gemeinsame Handelstage, ' + dd(b0.be.von) + ' bis ' + dd(b0.be.bis) : '') + '. ' +
        'Europäische Werte schließen vor der US-Börse; ihr Tages-Beta gegen SPY fällt dadurch eher zu niedrig aus. Pfund- und Franken-Werte reagieren hier nicht auf den Dollar-Regler (Kurs gegen Euro bleibt gleich). ' +
        'Werte heute: letzter Schluss aus kurse/&lt;Ticker&gt;.json, Umrechnung mit EUR/USD' + (eu ? ' ' + f(eu.letzter, 4) + ' (' + dd(eu.datum) + ')' : '') + ' aus quant.welt (Yahoo), Pfund und Franken über Kreuzkurse. ' +
        'Lineares Modell, Näherung, keine Prognose – echte Einbrüche verlaufen selten so gleichmäßig.';
    }

    function probe() {
      if (!M) { R('pcap').textContent = 'Keine SPY-Reihe in kurse/ – historische Probe nicht möglich.'; R('probe').innerHTML = ''; R('spark').innerHTML = ''; return; }
      R('pcap').textContent = 'Schlechteste Phasen des S&P 500 (über SPY) im verfügbaren Zeitraum ' + dd(M[0][0]) + ' bis ' + dd(M[M.length - 1][0]) + ' – und was die heutigen Positionen mit heutigen Stückzahlen damals gemacht hätten.';
      var W5 = worst(M, 5), W20 = worst(M, 20), h = '';
      [[W5, '5 Handelstage'], [W20, '20 Handelstage']].forEach(function (x) {
        var w = x[0]; if (!w) { h += '<div class="sz-pc"><h4>' + x[1] + '</h4><p class="d">Zu kurze Reihe.</p></div>'; return; }
        var tw = 0, td = 0, mod = 0, used = 0, skip = [];
        rows.forEach(function (r) {
          var a = closeAt(r.K, w.von), b = closeAt(r.K, w.bis);
          if (!a || !b || a[0] < shiftDays(w.von, -7)) { skip.push(r.p.tk); return; }
          var rr = b[1] / a[1] - 1; tw += r.wert; td += r.wert * rr; used++;
          if (r.be) mod += r.wert * r.be.b * w.r;
        });
        h += '<div class="sz-pc"><h4>Schlechteste ' + x[1] + '</h4><p class="d">' + dd(w.von) + ' bis ' + dd(w.bis) + ' (Schluss zu Schluss)</p><dl>' +
          '<dt>S&amp;P 500 (SPY)</dt><dd class="' + cls(w.r) + '">' + spc(w.r, 1) + '</dd>' +
          '<dt>Positionen, tatsächlich</dt><dd class="' + cls(td) + '">' + (tw ? spc(td / tw, 1) + ' · ' + sg(td, 0, ' €') : '–') + '</dd>' +
          '<dt>Beta-Modell hätte gesagt</dt><dd class="' + cls(mod) + '">' + (tw ? spc(mod / tw, 1) : '–') + '</dd>' +
          '</dl>' + (skip.length ? '<p class="d">Ohne ' + E(skip.join(', ')) + ' (keine Kurse in dem Zeitraum).</p>' : '') +
          '<button type="button" class="sz-btn" data-take="' + (w.r * 100).toFixed(1) + '">' + ic('target') + 'Als Szenario übernehmen</button></div>';
      });
      R('probe').innerHTML = rows.length ? h : '<p class="sz-sub">Keine Positionen gewählt.</p>';
      spark(W5, W20);
    }
    function shiftDays(d, n) { var t = new Date(d + 'T12:00:00Z'); t.setUTCDate(t.getUTCDate() + n); return t.toISOString().slice(0, 10); }

    function spark(W5, W20) {
      var box = R('spark'), A = M.filter(function (r) { return r[1] != null; });
      var Wd = Math.max(300, Math.round(box.clientWidth - 24 || 600)), H = 120, mt = 8, mb = 18, ml = 4, mr = 4;
      var lo = Infinity, hi = -Infinity; A.forEach(function (r) { lo = Math.min(lo, r[1]); hi = Math.max(hi, r[1]); });
      var X = function (i) { return ml + i / (A.length - 1) * (Wd - ml - mr); }, Y = function (v) { return mt + (hi - v) / (hi - lo || 1) * (H - mt - mb); };
      var ix = function (d) { for (var i = 0; i < A.length; i++) if (A[i][0] === d) return i; return -1; };
      var s = '<svg viewBox="0 0 ' + Wd + ' ' + H + '" role="img" aria-label="SPY-Schlusskurse mit den schlechtesten Phasen">';
      [[W20, '.10'], [W5, '.22']].forEach(function (x) { var w = x[0]; if (!w) return; var a = ix(w.von), b = ix(w.bis); if (a < 0 || b < 0) return; s += '<rect x="' + X(a).toFixed(1) + '" y="' + mt + '" width="' + Math.max(2, X(b) - X(a)).toFixed(1) + '" height="' + (H - mt - mb) + '" fill="var(--brick)" fill-opacity="' + x[1] + '"/>'; });
      s += '<path d="' + A.map(function (r, i) { return (i ? 'L' : 'M') + X(i).toFixed(1) + ' ' + Y(r[1]).toFixed(1); }).join('') + '" fill="none" stroke="var(--ink)" stroke-width="1.4"/>';
      s += '<text x="' + ml + '" y="' + (H - 4) + '" font-size="11" fill="var(--mut)">' + dd(A[0][0]) + '</text><text x="' + (Wd - mr) + '" y="' + (H - 4) + '" font-size="11" fill="var(--mut)" text-anchor="end">' + dd(A[A.length - 1][0]) + '</text>';
      s += '</svg>';
      box.innerHTML = '<div class="sz-cap"><span>SPY, Schlusskurse (kurse/SPY.json)</span><span>hell: schlechteste 20 Tage · dunkler: schlechteste 5 Tage</span></div>' + s;
    }

    /* ---------- Eigene Liste: Suche ---------- */
    var inTk = R('tk'), inN = R('n'), sug = root.querySelector('.sz-sug'), sugL = [], sugI = -1, pick = null;
    function closeSug() { sug.classList.remove('on'); sugI = -1; }
    function showSug() {
      var q = inTk.value.trim().toLowerCase(); pick = null;
      if (!q) { closeSug(); return; }
      var sc = [];
      U.forEach(function (u) { var t = u.ticker.toLowerCase(), n = (u.name || '').toLowerCase(), r = t === q ? 0 : t.indexOf(q) === 0 ? 1 : n.indexOf(q) === 0 ? 2 : n.indexOf(q) >= 0 ? 3 : t.indexOf(q) >= 0 ? 4 : -1; if (r >= 0) sc.push([r, u]); });
      sc.sort(function (a, b) { return a[0] - b[0] || a[1].ticker.localeCompare(b[1].ticker); });
      sugL = sc.slice(0, 8).map(function (x) { return x[1]; }); sugI = sugL.length ? 0 : -1;
      sug.innerHTML = sugL.length ? sugL.map(function (u, i) { return '<div data-t="' + E(u.ticker) + '"' + (i === sugI ? ' class="act"' : '') + '><b>' + E(u.ticker) + '</b><span>' + E(u.name || '') + '</span><em>' + E(u.waehrung || '') + '</em></div>'; }).join('') : '<div style="cursor:default"><span class="sz-sub">Kein Treffer im Universum</span></div>';
      sug.classList.add('on');
    }
    function choose(t) { pick = t; inTk.value = t; closeSug(); inN.focus(); }
    function add() {
      var t = pick || (byT[inTk.value.trim().toUpperCase()] ? inTk.value.trim().toUpperCase() : null), n = parseDe(inN.value);
      if (!t) { inTk.focus(); showSug(); return; }
      if (!(n > 0)) { inN.focus(); inN.style.borderColor = 'var(--brick)'; return; }
      inN.style.borderColor = '';
      var ex = S.liste.filter(function (x) { return x.tk === t; })[0];
      if (ex) ex.n = n; else S.liste.push({ tk: t, n: n });
      S.eigene = true; inTk.value = ''; inN.value = ''; pick = null;
      list(); sectorOptions(); load();
    }
    inTk.addEventListener('input', showSug);
    inTk.addEventListener('keydown', function (ev) {
      if ((ev.key === 'ArrowDown' || ev.key === 'ArrowUp') && sugL.length) { ev.preventDefault(); sugI = (sugI + (ev.key === 'ArrowDown' ? 1 : -1) + sugL.length) % sugL.length; sug.querySelectorAll('[data-t]').forEach(function (d, i) { d.classList.toggle('act', i === sugI); }); }
      else if (ev.key === 'Enter') { ev.preventDefault(); if (sug.classList.contains('on') && sugL[sugI]) choose(sugL[sugI].ticker); else add(); }
      else if (ev.key === 'Escape') closeSug();
    });
    inTk.addEventListener('blur', function () { setTimeout(closeSug, 120); });
    inN.addEventListener('keydown', function (ev) { if (ev.key === 'Enter') { ev.preventDefault(); add(); } });
    sug.addEventListener('mousedown', function (ev) { var d = ev.target.closest('[data-t]'); if (d) { ev.preventDefault(); choose(d.dataset.t); } });

    /* ---------- Ereignisse ---------- */
    root.addEventListener('input', function (ev) {
      var r = ev.target; if (!r.dataset || !r.dataset.s) return;
      S[r.dataset.s] = Number(r.value); compute();
    });
    root.addEventListener('change', function (ev) {
      var t = ev.target;
      if (t === selSek) { S.sek = t.value; compute(); }
      else if (t.dataset && t.dataset.c) { S[t.dataset.c] = t.checked; sectorOptions(); load(); }
    });
    root.addEventListener('click', function (ev) {
      var b = ev.target.closest('button'); if (!b || !root.contains(b)) return;
      if (b.dataset.a === 'add') add();
      else if (b.dataset.a === 'reset') { S.m = 0; S.s = 0; S.d = 0; compute(); }
      else if (b.dataset.del != null) { S.liste.splice(Number(b.dataset.del), 1); list(); sectorOptions(); load(); }
      else if (b.dataset.p) { var v = b.dataset.p.split(',').map(Number); S.m = v[0]; S.s = v[1]; S.d = v[2]; compute(); }
      else if (b.dataset.take) { S.m = Math.max(-20, Math.min(20, Math.round(Number(b.dataset.take) * 2) / 2)); S.s = 0; S.d = 0; compute(); }
    });

    var ro = null, lw = 0;
    if (window.ResizeObserver) { ro = new ResizeObserver(function () { var w = root.clientWidth; if (M && Math.abs(w - lw) > 8) { lw = w; probe(); } }); ro.observe(root); }
    el.__szCleanup = function () { alive = false; if (ro) ro.disconnect(); };

    list(); sectorOptions(); load();
  }

  (window.deskMods = window.deskMods || {})['szenario'] = {
    titel: 'Was wäre, wenn …',
    kurz: 'Markt, Sektor oder Dollar bewegen und sehen, was Papierdepot und eigene Liste dabei machen würden – mit Beta und historischer Probe.',
    icon: 'target',
    render: render
  };
})();
