/* Positions- & Risikorechner (Modul, 19.12.2026)
   Rechenhilfe für den Vorwärtstest: Stückzahl nach Risiko-Budget und Positionsgrenze, Abstände in % und ATR(14),
   Kurs-Chart mit ziehbaren Linien. Daten: window.D (universe, quant.papier, quant.welt, quant.monitor) und
   kurse/<TICKER>.json ([datum, schluss, ?, ?, eröffnung, hoch, tief]). Kein Netz außer den lokalen Dateien. */
(function () {
  'use strict';
  var LS = 'desk-rechner';
  var VORGABE = { kapital: 10000, risiko: 0.75, maxpos: 15 }; /* QUESTIONS.md 19.12.2026 */

  var CSS = [
    '.mr{color:var(--ink);font-family:var(--ff);font-size:14.5px;line-height:1.5}',
    '.mr *{box-sizing:border-box}',
    '.mr .mr-head{display:flex;align-items:baseline;gap:4px 12px;flex-wrap:wrap;margin:0 0 14px}',
    '.mr .mr-head h3{font-family:var(--fd);font-size:20px;line-height:1.25;font-weight:600;margin:0;display:flex;align-items:center;gap:8px;text-transform:none;letter-spacing:-.01em;color:var(--ink)}',
    '.mr .mr-head h3 .ic{width:18px;height:18px;color:var(--acc)}',
    '.mr-sub{color:var(--mut);font-size:13.5px;margin:0}',
    '.mr-grid{display:grid;grid-template-columns:minmax(290px,370px) minmax(0,1fr);grid-template-rows:auto 1fr;grid-template-areas:"a o" "b o";gap:12px 16px;align-items:start}',
    '.mr-in1{grid-area:a}.mr-in2{grid-area:b}.mr-out{grid-area:o;min-width:0}',
    '@media (max-width:860px){.mr-grid{grid-template-columns:minmax(0,1fr);grid-template-rows:none;grid-template-areas:"a" "o" "b"}}',
    'html[data-skin=term] .mr{font-family:var(--mono);font-size:13px}html[data-skin=term] .mr .mr-head h3,html[data-skin=term] .mr-bt,html[data-skin=term] .mr-fig .v{font-family:var(--mono)}',
    '.mr-box{border:1px solid var(--line);border-radius:var(--r2);background:var(--pan);padding:14px}',
    '.mr-box+.mr-box{margin-top:12px}',
    '.mr-bt{font-family:var(--fd);font-size:14px;font-weight:600;margin:0 0 10px;display:flex;align-items:baseline;gap:2px 8px;justify-content:space-between;flex-wrap:wrap}',
    '.mr-bt small{font-family:inherit;font-weight:400;color:var(--mut);font-size:12.5px}',
    '.mr-lbl{display:block;font-size:12.5px;color:var(--mut);margin:0 0 4px}',
    '.mr .mr-inp{width:100%;min-height:36px;height:36px;padding:0 10px;border:1px solid var(--line);border-radius:var(--r2);background:var(--pan2);color:var(--ink);font:inherit;font-size:14.5px;font-variant-numeric:tabular-nums;flex:none;max-width:none;margin:0}',
    '.mr .mr-inp:focus{outline:none;border-color:var(--acc)}',
    '.mr .mr-inp.mr-bad{border-color:var(--brick)}',
    '.mr button:focus-visible,.mr input[type=range]:focus-visible,.mr-hit:focus-visible{outline:2px solid var(--acc);outline-offset:1px}',
    '.mr-f{position:relative;margin:0 0 12px}',
    '.mr-f:last-child{margin-bottom:0}',
    '.mr-sug{position:absolute;left:0;right:0;top:100%;z-index:30;margin-top:2px;background:var(--pan);border:1px solid var(--line);border-radius:var(--r2);max-height:290px;overflow:auto;display:none}',
    '.mr-sug.on{display:block}',
    '.mr-sug div{display:flex;gap:10px;align-items:baseline;padding:7px 10px;cursor:pointer;border-bottom:1px solid var(--line)}',
    '.mr-sug div:last-child{border-bottom:0}',
    '.mr-sug div.act,.mr-sug div:hover{background:var(--pan2)}',
    '.mr-sug b{font-weight:600;min-width:64px;font-variant-numeric:tabular-nums}',
    '.mr-sug span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}',
    '.mr-sug em{font-style:normal;color:var(--mut);font-size:12px;white-space:nowrap}',
    '.mr-meta{font-size:12.5px;color:var(--mut);margin-top:5px;min-height:19px}',
    '.mr-seg{display:grid;grid-template-columns:1fr 1fr;border:1px solid var(--line);border-radius:var(--r2);overflow:hidden}',
    '.mr-seg button{all:unset;box-sizing:border-box;text-align:center;padding:7px 8px;cursor:pointer;font-size:14px;color:var(--mut);display:flex;align-items:center;justify-content:center;gap:6px}',
    '.mr-seg button+button{border-left:1px solid var(--line)}',
    '.mr-seg button[aria-pressed=true]{background:var(--pan2);color:var(--ink);font-weight:600;box-shadow:inset 0 -2px 0 var(--acc)}',
    '.mr-seg .ic{width:15px;height:15px}',
    '.mr-r3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;align-items:end}',
    '.mr-sl{margin:12px 0 0}',
    '.mr-sl .mr-sh{display:flex;justify-content:space-between;gap:8px;font-size:12.5px;color:var(--mut)}',
    '.mr-sl .mr-sh b{color:var(--ink);font-weight:600;font-variant-numeric:tabular-nums}',
    '.mr .mr-sl input[type=range]{width:100%;margin:4px 0 0;accent-color:var(--acc);min-height:24px;padding:0;border:0;background:transparent}',
    '.mr-link{all:unset;cursor:pointer;color:var(--acc);font-size:12.5px;text-decoration:underline;text-underline-offset:2px}',
    '.mr-fx{font-size:12.5px;color:var(--mut);margin-top:6px}',
    '.mr-fx b{color:var(--ink);font-weight:600}',
    '.mr-picks{display:flex;flex-wrap:wrap;gap:6px}',
    '.mr-picks button{all:unset;box-sizing:border-box;cursor:pointer;border:1px solid var(--line);border-radius:var(--r2);padding:4px 9px;font-size:13px;font-variant-numeric:tabular-nums;color:var(--ink)}',
    '.mr-picks button:hover{background:var(--pan2)}',
    '.mr-figs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));border:1px solid var(--line);border-radius:var(--r2);overflow:hidden;background:var(--pan)}',
    '.mr-fig{padding:11px 13px;border-right:1px solid var(--line);border-bottom:1px solid var(--line);min-width:0}',
    '.mr-fig:nth-child(3n){border-right:0}',
    '.mr-fig:nth-last-child(-n+3){border-bottom:0}',
    '.mr-fig .k{font-size:12.5px;color:var(--mut)}',
    '.mr-fig .v{font-family:var(--fd);font-size:22px;font-weight:600;line-height:1.25;font-variant-numeric:tabular-nums;white-space:nowrap}',
    '.mr-fig .s{font-size:12.5px;color:var(--mut);font-variant-numeric:tabular-nums}',
    '.mr-fig.main .v{font-size:28px}',
    '@media (max-width:560px){.mr-figs{grid-template-columns:repeat(2,minmax(0,1fr))}.mr-fig:nth-child(3n){border-right:1px solid var(--line)}.mr-fig:nth-child(2n){border-right:0}.mr-fig:nth-last-child(-n+3){border-bottom:1px solid var(--line)}.mr-fig:nth-last-child(-n+2){border-bottom:0}.mr-fig .v{font-size:19px}.mr-fig.main .v{font-size:23px}}',
    '.mr-msg{display:flex;gap:8px;align-items:flex-start;border:1px solid var(--line);border-left:3px solid var(--ochre);border-radius:var(--r2);padding:8px 11px;margin:12px 0 0;font-size:13.5px;background:var(--pan)}',
    '.mr-msg .ic{width:16px;height:16px;flex:none;margin-top:2px;color:var(--ochre)}',
    '.mr-msg.bad{border-left-color:var(--brick)}.mr-msg.bad .ic{color:var(--brick)}',
    '.mr-tab{width:100%;border-collapse:collapse;font-size:13.5px;margin:12px 0 0;font-variant-numeric:tabular-nums}',
    '.mr-tab th,.mr-tab td{padding:6px 8px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}',
    '.mr-tab th{font-weight:400;color:var(--mut);font-size:12.5px}',
    '.mr-tab th:first-child,.mr-tab td:first-child{text-align:left;padding-left:0}',
    '.mr-tab td:last-child,.mr-tab th:last-child{padding-right:0}',
    '.mr-tab tr:last-child td{border-bottom:0}',
    '.mr-dot{display:inline-block;width:10px;height:2px;vertical-align:middle;margin-right:6px}',
    '.mr-ch{margin-top:12px;border:1px solid var(--line);border-radius:var(--r2);background:var(--pan);padding:10px 10px 6px}',
    '.mr-ch svg{display:block;width:100%;height:auto;touch-action:none;user-select:none;-webkit-user-select:none}',
    '.mr-ch .mr-cap{display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;font-size:12.5px;color:var(--mut);margin:0 2px 6px}',
    '.mr-hit{cursor:ns-resize;outline:none}',
    '.mr-note{font-size:12.5px;color:var(--mut);margin:12px 0 0}',
    '.mr-empty{color:var(--mut);font-size:13.5px;padding:24px 0;text-align:center}',
    '.mr .num{font-variant-numeric:tabular-nums}'
  ].join('\n');

  /* ---------- Helfer ---------- */
  var NFC = {};
  function nf(d) { return NFC[d] || (NFC[d] = new Intl.NumberFormat('de-DE', { minimumFractionDigits: d, maximumFractionDigits: d })); }
  function f(x, d) { return x == null || !isFinite(x) ? '–' : nf(d == null ? 2 : d).format(x).replace(/^-/, '−'); }
  function pdec(p) { p = Math.abs(p); return p >= 10 ? 2 : p >= 1 ? 3 : 4; }
  function fp(p) { return f(p, pdec(p)); }
  function pc(x, d) { return x == null || !isFinite(x) ? '–' : f(x * 100, d == null ? 1 : d) + ' %'; }
  function E(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function dd(s) { return s ? s.slice(8, 10) + '.' + s.slice(5, 7) + '.' + s.slice(0, 4) : ''; }
  function ic(n) { return '<svg class="ic" aria-hidden="true"><use href="#i-' + n + '"/></svg>'; }
  function parseDe(s) {
    s = String(s == null ? '' : s).trim().replace(/\s|€|\$|%/g, '');
    if (!s) return null;
    if (s.indexOf(',') >= 0) s = s.replace(/\./g, '').replace(',', '.');
    else if (/^\d{1,3}(\.\d{3})+$/.test(s)) s = s.replace(/\./g, '');
    var v = Number(s);
    return isFinite(v) ? v : null;
  }
  var CUR = { USD: '$', EUR: '€', GBp: 'p', GBP: '£', CHF: 'CHF', SEK: 'SEK', NOK: 'NOK', DKK: 'DKK' };
  function cur(w) { return CUR[w] || w || ''; }
  function Q() { return (window.D && window.D.quant) || {}; }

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

  /* ATR(14) nach Wilder: True Range = max(H−L, |H−C₋₁|, |L−C₋₁|), Start = Mittel der ersten 14, dann (A·13+TR)/14 */
  function atr14(K) {
    var tr = [];
    for (var i = 1; i < K.length; i++) {
      var h = K[i][5], l = K[i][6], c0 = K[i - 1][1];
      if (h == null || l == null || c0 == null || !(h >= l)) continue;
      tr.push(Math.max(h - l, Math.abs(h - c0), Math.abs(l - c0)));
    }
    if (tr.length < 15) return null;
    var a = 0; for (var j = 0; j < 14; j++) a += tr[j]; a /= 14;
    for (var m = 14; m < tr.length; m++) a = (a * 13 + tr[m]) / 14;
    return a;
  }

  /* Wechselkurs: Einheiten der Währung je 1 €, nur aus den Daten des Desks */
  function fxRow(sym) {
    var G = Q().welt || [];
    for (var i = 0; i < G.length; i++) { var Z = G[i].zeilen || []; for (var j = 0; j < Z.length; j++) if (Z[j].symbol === sym && Z[j].letzter) return Z[j]; }
    return null;
  }
  function monRow(code) {
    var G = Q().monitor || [];
    for (var i = 0; i < G.length; i++) { var Z = G[i].zeilen || []; for (var j = 0; j < Z.length; j++) if (Z[j].code === code && Z[j].wert) return Z[j]; }
    return null;
  }
  function eurusd() {
    var r = fxRow('EURUSD=X');
    if (r) return { rate: r.letzter, datum: r.datum, quelle: 'Yahoo Finance, Tagesschluss (Weltmärkte, quant.welt)' };
    var m = monRow('DEXUSEU');
    if (m) return { rate: m.wert, datum: m.stand, quelle: 'FRED DEXUSEU (quant.monitor)' };
    return null;
  }
  function fxData(w) {
    if (!w || w === 'EUR') return { rate: 1, eur: true };
    var eu = eurusd();
    if (w === 'USD') return eu ? { rate: eu.rate, datum: eu.datum, txt: 'EUR/USD', quelle: eu.quelle } : null;
    if (w === 'GBp' || w === 'GBP') {
      var g = fxRow('GBPUSD=X');
      if (!eu || !g) return null;
      var d = eu.datum < g.datum ? eu.datum : g.datum;
      return { rate: eu.rate / g.letzter * (w === 'GBp' ? 100 : 1), datum: d, txt: w === 'GBp' ? 'Pence je Euro' : 'EUR/GBP', quelle: 'abgeleitet aus EUR/USD ' + f(eu.rate, 4) + ' ÷ GBP/USD ' + f(g.letzter, 4) + ', Yahoo Finance (quant.welt)' };
    }
    if (w === 'CHF') {
      var c = fxRow('USDCHF=X');
      if (!eu || !c) return null;
      var d2 = eu.datum < c.datum ? eu.datum : c.datum;
      return { rate: eu.rate * c.letzter, datum: d2, txt: 'EUR/CHF', quelle: 'abgeleitet aus EUR/USD ' + f(eu.rate, 4) + ' × USD/CHF ' + f(c.letzter, 4) + ', Yahoo Finance (quant.welt)' };
    }
    return null;
  }

  function universe() {
    var D = window.D || {}, U = (D.universe || []).slice(), seen = {};
    U.forEach(function (u) { seen[u.ticker] = 1; });
    (Q().instrumente || []).forEach(function (i) { if (!seen[i.ticker]) { seen[i.ticker] = 1; U.push({ ticker: i.ticker, name: i.name, sector: i.branche, waehrung: i.waehrung, isin: i.isin }); } });
    return U;
  }

  function loadState() {
    var s = {};
    try { s = JSON.parse(localStorage.getItem(LS) || '{}') || {}; } catch (e) { s = {}; }
    return {
      kapital: s.kapital > 0 ? s.kapital : VORGABE.kapital,
      risiko: s.risiko > 0 ? s.risiko : VORGABE.risiko,
      maxpos: s.maxpos > 0 ? s.maxpos : VORGABE.maxpos,
      tk: s.tk || null, dir: s.dir === 'short' ? 'short' : 'long',
      ein: s.ein > 0 ? s.ein : null, stop: s.stop > 0 ? s.stop : null, ziel: s.ziel > 0 ? s.ziel : null,
      fx: s.fx && typeof s.fx === 'object' ? s.fx : {}
    };
  }

  function injectCss() {
    if (document.getElementById('mod-rechner-css')) return;
    var st = document.createElement('style'); st.id = 'mod-rechner-css'; st.textContent = CSS; document.head.appendChild(st);
  }

  /* ---------- Modul ---------- */
  function render(el) {
    injectCss();
    if (el.__mrCleanup) { try { el.__mrCleanup(); } catch (e) { } }
    if (!window.D) {
      el.innerHTML = '<div class="mr"><p class="mr-empty">Daten werden geladen …</p></div>';
      var once = function () { window.removeEventListener('desk-data', once); render(el); };
      window.addEventListener('desk-data', once);
      el.__mrCleanup = function () { window.removeEventListener('desk-data', once); };
      return;
    }

    var S = loadState();
    var arg = window.deskWzArg; if (arg && arg.mod === 'rechner' && arg.tk) { window.deskWzArg = null; if (arg.tk !== S.tk) { S.tk = arg.tk; S.ein = S.stop = S.ziel = null; } if (arg.dir === 'short' || arg.dir === 'long') S.dir = arg.dir; }
    var U = universe();
    var byT = {}; U.forEach(function (u) { byT[u.ticker] = u; });
    var papier = ((Q().papier || {}).positionen || []).filter(function (p) { return p.status === 'offen' && byT[p.ticker]; });
    if (!S.tk || !byT[S.tk]) { S.tk = papier.length ? papier[papier.length - 1].ticker : (U[0] && U[0].ticker); S.ein = S.stop = S.ziel = null; }

    var K = null, ATR = null, kStand = '', loadTok = 0, chartScale = null, drag = null;

    el.innerHTML =
      '<div class="mr">' +
      '<div class="mr-head"><h3>' + ic('scale') + 'Positions- &amp; Risikorechner</h3><p class="mr-sub">Wie viele Stück, damit ein ausgelöster Stop höchstens den festgelegten Anteil des Kapitals kostet.</p></div>' +
      '<div class="mr-grid">' +
      '<div class="mr-in mr-in1">' +
      '<div class="mr-box">' +
      '<div class="mr-f"><label class="mr-lbl" for="mr-tk">Wert</label>' +
      '<input class="mr-inp" id="mr-tk" type="text" autocomplete="off" spellcheck="false" role="combobox" aria-autocomplete="list" aria-expanded="false" placeholder="Ticker oder Name">' +
      '<div class="mr-sug" role="listbox"></div><div class="mr-meta" data-r="meta"></div></div>' +
      '<div class="mr-f"><div class="mr-seg" role="group" aria-label="Richtung"><button type="button" data-dir="long">' + ic('trending-up') + 'Long</button><button type="button" data-dir="short">' + ic('trending-down') + 'Short</button></div></div>' +
      '<div class="mr-r3">' +
      '<div><label class="mr-lbl" for="mr-ein">Einstieg</label><input class="mr-inp" id="mr-ein" data-k="ein" type="text" inputmode="decimal"></div>' +
      '<div><label class="mr-lbl" for="mr-stop">Stop</label><input class="mr-inp" id="mr-stop" data-k="stop" type="text" inputmode="decimal"></div>' +
      '<div><label class="mr-lbl" for="mr-ziel">Ziel</label><input class="mr-inp" id="mr-ziel" data-k="ziel" type="text" inputmode="decimal"></div>' +
      '</div>' +
      '<div class="mr-sl"><div class="mr-sh"><label for="mr-s-stop">Stop-Abstand</label><b data-r="sl-stop"></b></div><input id="mr-s-stop" type="range" min="0.25" max="6" step="0.05"></div>' +
      '<div class="mr-sl"><div class="mr-sh"><label for="mr-s-ziel">Ziel als Vielfaches des Risikos</label><b data-r="sl-ziel"></b></div><input id="mr-s-ziel" type="range" min="0.5" max="8" step="0.05"></div>' +
      '</div></div><div class="mr-in mr-in2">' +
      '<div class="mr-box"><div class="mr-bt">Vorgaben<button type="button" class="mr-link" data-a="reset">Standard</button></div>' +
      '<div class="mr-r3">' +
      '<div><label class="mr-lbl" for="mr-kap">Kapital €</label><input class="mr-inp" id="mr-kap" data-k="kapital" type="text" inputmode="decimal"></div>' +
      '<div><label class="mr-lbl" for="mr-ris">Risiko je Idee %</label><input class="mr-inp" id="mr-ris" data-k="risiko" type="text" inputmode="decimal"></div>' +
      '<div><label class="mr-lbl" for="mr-max">Max. Position %</label><input class="mr-inp" id="mr-max" data-k="maxpos" type="text" inputmode="decimal"></div>' +
      '</div><p class="mr-fx" style="margin-top:8px">Standard nach Nutzer-Entscheidung vom 19.12.2026: 10.000 €, 0,75 % je Idee, höchstens 15 % je Position. Wird nur in diesem Browser gespeichert.</p></div>' +
      '<div class="mr-box" data-r="fxbox"></div>' +
      (papier.length ? '<div class="mr-box"><div class="mr-bt">Aus dem Papierdepot <small>Einstieg, Stop und Ziel laut Regel</small></div><div class="mr-picks">' +
        papier.map(function (p) { return '<button type="button" data-pick="' + E(p.id) + '" title="' + E(p.name + ' · gekauft ' + dd(p.entry_date) + ' zu ' + fp(p.entry_px)) + '">' + E(p.ticker) + '</button>'; }).join('') + '</div></div>' : '') +
      '</div>' +
      '<div class="mr-out">' +
      '<div class="mr-figs" data-r="figs"></div>' +
      '<div data-r="msgs"></div>' +
      '<table class="mr-tab" data-r="tab"></table>' +
      '<div class="mr-ch"><div class="mr-cap"><span data-r="cap1"></span><span>Linien Stop und Ziel lassen sich ziehen</span></div><div data-r="chart"></div></div>' +
      '</div></div>' +
      '<p class="mr-note">Rechenhilfe für den Vorwärtstest – keine Anlageberatung, die App löst keine Order aus. <span data-r="src"></span></p>' +
      '</div>';

    var root = el.querySelector('.mr');
    function R(n) { return root.querySelector('[data-r="' + n + '"]'); }
    var inTk = root.querySelector('#mr-tk'), sug = root.querySelector('.mr-sug');
    var slStop = root.querySelector('#mr-s-stop'), slZiel = root.querySelector('#mr-s-ziel');
    var numIn = Array.prototype.slice.call(root.querySelectorAll('input[data-k]'));

    function save() {
      try { localStorage.setItem(LS, JSON.stringify({ kapital: S.kapital, risiko: S.risiko, maxpos: S.maxpos, tk: S.tk, dir: S.dir, ein: S.ein, stop: S.stop, ziel: S.ziel, fx: S.fx })); } catch (e) { }
    }
    function sgn() { return S.dir === 'long' ? 1 : -1; }
    function unit() { return ATR || (S.ein ? S.ein * 0.01 : null); } /* ohne ATR: Schieberegler in 1-%-Schritten */

    function fxNow() {
      var w = (byT[S.tk] || {}).waehrung || 'EUR';
      var d = fxData(w), own = S.fx[w];
      if (own > 0) return { rate: own, own: true, data: d, w: w };
      if (d) return { rate: d.rate, data: d, w: w };
      return { rate: null, data: null, w: w };
    }

    function calc() {
      var o = { ok: false };
      var e = S.ein, st = S.stop, z = S.ziel, s = sgn(), fx = fxNow();
      o.fx = fx;
      if (!(e > 0) || !(st > 0) || !(z > 0)) { o.err = 'Einstieg, Stop und Ziel eintragen.'; return o; }
      if (s * (e - st) <= 0 || s * (z - e) <= 0) {
        o.err = S.dir === 'long' ? 'Bei Long muss der Stop unter dem Einstieg und das Ziel darüber liegen.' : 'Bei Short muss der Stop über dem Einstieg und das Ziel darunter liegen.';
        return o;
      }
      o.rps = Math.abs(e - st); o.cps = Math.abs(z - e);
      o.stopPct = o.rps / e; o.zielPct = o.cps / e;
      o.stopAtr = ATR ? o.rps / ATR : null; o.zielAtr = ATR ? o.cps / ATR : null;
      o.crv = o.cps / o.rps; o.be = 1 / (1 + o.crv);
      if (!(fx.rate > 0)) { o.err = 'nofx'; o.partial = true; return o; }
      var budget = S.kapital * S.risiko / 100, maxWert = S.kapital * S.maxpos / 100;
      var rpsE = o.rps / fx.rate, pxE = e / fx.rate;
      o.budget = budget; o.maxWert = maxWert;
      o.nRisk = Math.floor(budget / rpsE + 1e-9); o.nMax = Math.floor(maxWert / pxE + 1e-9);
      o.n = Math.max(0, Math.min(o.nRisk, o.nMax)); o.limit = o.nMax < o.nRisk;
      o.wert = o.n * pxE; o.wertLok = o.n * e;
      o.risk = o.n * rpsE; o.chance = o.n * o.cps / fx.rate;
      o.ok = true;
      return o;
    }

    function fig(k, v, s, main) { return '<div class="mr-fig' + (main ? ' main' : '') + '"><div class="k">' + k + '</div><div class="v">' + v + '</div><div class="s">' + (s || '&nbsp;') + '</div></div>'; }

    function paint(skip) {
      var u = byT[S.tk] || {}, w = u.waehrung || 'EUR', c = cur(w), o = calc();
      /* Eingaben */
      numIn.forEach(function (i) {
        if (i === skip) return;
        var k = i.dataset.k, v = S[k];
        i.value = v == null ? '' : (k === 'kapital' ? f(v, 0) : k === 'risiko' || k === 'maxpos' ? f(v, 2).replace(/,?0+$/, '') : fp(v));
        i.classList.remove('mr-bad');
      });
      if (!o.ok && o.err && o.err !== 'nofx' && o.err.indexOf('muss') > 0) { root.querySelector('#mr-stop').classList.add('mr-bad'); root.querySelector('#mr-ziel').classList.add('mr-bad'); }
      root.querySelectorAll('[data-dir]').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.dir === S.dir ? 'true' : 'false'); });
      /* Schieberegler */
      var un = unit();
      if (o.rps != null && un) {
        if (skip !== slStop) slStop.value = Math.min(6, Math.max(0.25, o.rps / un));
        if (skip !== slZiel) slZiel.value = Math.min(8, Math.max(0.5, o.crv));
        R('sl-stop').textContent = (ATR ? f(o.rps / ATR, 2) + ' ATR' : f(o.stopPct * 100, 1) + ' %') + ' · ' + (ATR ? pc(o.stopPct) + ' · ' : '') + fp(o.rps) + ' ' + c;
        R('sl-ziel').textContent = f(o.crv, 2) + ' × · ' + pc(o.zielPct) + (ATR ? ' · ' + f(o.zielAtr, 2) + ' ATR' : '');
      } else { R('sl-stop').textContent = '–'; R('sl-ziel').textContent = '–'; }
      /* Kennzahlen */
      var h = '';
      if (o.ok) {
        h += fig('Stückzahl', f(o.n, 0), 'nach Risiko ' + f(o.nRisk, 0) + ' · Grenze ' + f(o.nMax, 0), true);
        h += fig('Positionswert', f(o.wert, 2) + ' €', pc(o.wert / S.kapital) + ' des Kapitals' + (w !== 'EUR' ? ' · ' + f(o.wertLok, 2) + ' ' + c : ''));
        h += fig('Chance / Risiko', f(o.crv, 2), 'Ausgleich ab ' + pc(o.be, 0) + ' Treffern');
        h += fig('Risiko am Stop', f(o.risk, 2) + ' €', pc(o.risk / S.kapital, 2) + ' des Kapitals (Vorgabe ' + f(S.risiko, 2) + ' %)');
        h += fig('Chance am Ziel', f(o.chance, 2) + ' €', pc(o.chance / S.kapital, 2) + ' des Kapitals');
        h += fig('ATR(14)', ATR ? fp(ATR) + ' ' + c : '–', ATR ? pc(ATR / S.ein) + ' vom Einstieg' : 'zu wenig Kursdaten');
      } else {
        var dash = '–';
        h += fig('Stückzahl', dash, '', true) + fig('Positionswert', dash) + fig('Chance / Risiko', o.crv ? f(o.crv, 2) : dash, o.be ? 'Ausgleich ab ' + pc(o.be, 0) + ' Treffern' : '') +
          fig('Risiko am Stop', dash) + fig('Chance am Ziel', dash) + fig('ATR(14)', ATR ? fp(ATR) + ' ' + c : dash, ATR && S.ein ? pc(ATR / S.ein) + ' vom Einstieg' : '');
      }
      R('figs').innerHTML = h;
      /* Hinweise */
      var m = '';
      if (o.err && o.err !== 'nofx') m += '<div class="mr-msg bad">' + ic('circle-x') + '<div>' + E(o.err) + '</div></div>';
      if (o.err === 'nofx') m += '<div class="mr-msg bad">' + ic('circle-x') + '<div>Für ' + E(w) + ' hat der Desk keinen Wechselkurs. Bitte im Feld Währung einen Kurs eintragen, sonst lässt sich die Stückzahl in Euro nicht rechnen.</div></div>';
      if (o.ok && o.limit) m += '<div class="mr-msg">' + ic('triangle-alert') + '<div>Die Grenze von ' + f(S.maxpos, 0) + ' % (' + f(o.maxWert, 0) + ' €) begrenzt die Stückzahl: nach Risiko wären es ' + f(o.nRisk, 0) + ' Stück. Das tatsächliche Risiko liegt dadurch bei ' + pc(o.risk / S.kapital, 2) + ' statt ' + f(S.risiko, 2) + ' %.</div></div>';
      if (o.ok && o.n === 0) m += '<div class="mr-msg bad">' + ic('octagon-x') + '<div>Schon ein Stück übersteigt ' + (o.nMax < 1 ? 'die Positionsgrenze' : 'das Risiko-Budget von ' + f(o.budget, 2) + ' €') + '. Stop enger setzen oder Vorgaben prüfen.</div></div>';
      if (o.ok && ATR && o.stopAtr < 1) m += '<div class="mr-msg">' + ic('info') + '<div>Der Stop liegt näher als eine Tagesschwankung (ATR). Normales Rauschen kann ihn auslösen.</div></div>';
      R('msgs').innerHTML = m;
      /* Abstände */
      var t = '<tr><th>Linie</th><th>Kurs</th><th>Abstand</th><th>in ATR</th></tr>';
      t += '<tr><td><span class="mr-dot" style="background:var(--ink)"></span>Einstieg</td><td>' + (S.ein ? fp(S.ein) + ' ' + c : '–') + '</td><td></td><td></td></tr>';
      t += '<tr><td><span class="mr-dot" style="background:var(--brick)"></span>Stop</td><td>' + (S.stop ? fp(S.stop) + ' ' + c : '–') + '</td><td>' + (o.rps != null ? (S.dir === 'long' ? '−' : '+') + pc(o.stopPct, 2) : '–') + '</td><td>' + (o.stopAtr != null ? f(o.stopAtr, 2) : '–') + '</td></tr>';
      t += '<tr><td><span class="mr-dot" style="background:var(--moss)"></span>Ziel</td><td>' + (S.ziel ? fp(S.ziel) + ' ' + c : '–') + '</td><td>' + (o.cps != null ? (S.dir === 'long' ? '+' : '−') + pc(o.zielPct, 2) : '–') + '</td><td>' + (o.zielAtr != null ? f(o.zielAtr, 2) : '–') + '</td></tr>';
      R('tab').innerHTML = t;
      paintFx(o);
      if (drag) placeLines(); else drawChart();
      save();
    }

    function paintFx(o) {
      var fx = o.fx, box = R('fxbox'), w = fx.w;
      if (w === 'EUR') { box.innerHTML = '<div class="mr-bt">Währung</div><p class="mr-fx" style="margin:0">Der Wert notiert in Euro, keine Umrechnung nötig.</p>'; box.dataset.w = 'EUR'; return; }
      var d = fx.data;
      var lab = w === 'USD' ? 'US-Dollar je 1 €' : w === 'GBp' ? 'Pence je 1 €' : w === 'GBP' ? 'Pfund je 1 €' : E(w) + ' je 1 €';
      var info = d ? '<b>' + f(d.rate, 4) + '</b> · ' + E(d.txt || '') + ', Stand ' + dd(d.datum) + ' · ' + E(d.quelle) : 'Für ' + E(w) + ' liegt im Desk kein Wechselkurs vor. Bitte selbst eintragen (' + lab + ').';
      if (box.dataset.w !== w) {
        box.dataset.w = w;
        box.innerHTML = '<div class="mr-bt">Währung <small>' + E(w) + '</small></div>' +
          '<label class="mr-lbl" for="mr-fx">' + lab + '</label><input class="mr-inp" id="mr-fx" type="text" inputmode="decimal">' +
          '<p class="mr-fx" data-r="fxinfo"></p>';
        var inp = box.querySelector('#mr-fx');
        inp.addEventListener('input', function () { var v = parseDe(inp.value); if (v > 0) S.fx[w] = v; else delete S.fx[w]; paint(inp); });
        inp.addEventListener('blur', function () { paint(); });
        box.addEventListener('click', function (ev) { if (ev.target.closest('[data-a="fxreset"]')) { delete S.fx[fx.w]; box.dataset.w = ''; paint(); } });
      }
      var inp2 = box.querySelector('#mr-fx');
      if (document.activeElement !== inp2) inp2.value = fx.rate > 0 ? f(fx.rate, 4) : '';
      box.querySelector('[data-r="fxinfo"]').innerHTML = fx.own ? 'Eigener Kurs. ' + (d ? 'Daten des Desks: ' + info + ' · <button type="button" class="mr-link" data-a="fxreset">übernehmen</button>' : E('Im Desk liegt kein Kurs vor.')) : info;
    }

    /* ---------- Chart ---------- */
    function drawChart() {
      var box = R('chart');
      if (!K) { box.innerHTML = '<p class="mr-empty">' + (loadTok ? 'Kurse werden geladen …' : 'Keine Kursreihe für diesen Wert.') + '</p>'; R('cap1').textContent = ''; return; }
      var A = K.slice(-120).filter(function (r) { return r[1] != null; });
      var W = Math.max(300, Math.round(box.clientWidth || 600)), H = W < 520 ? 230 : 290;
      var ml = 6, mr = W < 520 ? 66 : 78, mt = 10, mb = 22, iw = W - ml - mr, ih = H - mt - mb;
      var lo = Infinity, hi = -Infinity;
      A.forEach(function (r) { var l = r[6] != null ? r[6] : r[1], h = r[5] != null ? r[5] : r[1]; if (l < lo) lo = l; if (h > hi) hi = h; });
      [S.ein, S.stop, S.ziel].forEach(function (v) { if (v > 0) { if (v < lo) lo = v; if (v > hi) hi = v; } });
      var pad = (hi - lo) * 0.06 || hi * 0.02; lo -= pad; hi += pad;
      chartScale = { lo: lo, hi: hi, mt: mt, ih: ih, ml: ml, iw: iw, W: W, H: H };
      var X = function (i) { return ml + (A.length > 1 ? i / (A.length - 1) : 0.5) * iw; };
      var Y = function (v) { return mt + (hi - v) / (hi - lo) * ih; };
      var s = '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Schlusskurse der letzten ' + A.length + ' Handelstage mit Einstieg, Stop und Ziel">';
      /* Raster */
      var step = niceStep((hi - lo) / 4), g0 = Math.ceil(lo / step) * step;
      for (var g = g0; g <= hi; g += step) { var y = Y(g); s += '<line x1="' + ml + '" x2="' + (ml + iw) + '" y1="' + y.toFixed(1) + '" y2="' + y.toFixed(1) + '" stroke="var(--line)" stroke-width="1"/><text x="' + (W - 4) + '" y="' + (y + 4).toFixed(1) + '" text-anchor="end" font-size="11" fill="var(--mut)" class="num">' + E(f(g, step < 1 ? 2 : 0)) + '</text>'; }
      /* Datumsachse */
      [0, Math.floor((A.length - 1) / 2), A.length - 1].forEach(function (i, k) {
        var d = A[i][0]; s += '<text x="' + X(i).toFixed(1) + '" y="' + (H - 6) + '" font-size="11" fill="var(--mut)" text-anchor="' + (k === 0 ? 'start' : k === 2 ? 'end' : 'middle') + '">' + d.slice(8, 10) + '.' + d.slice(5, 7) + '.' + d.slice(2, 4) + '</text>';
      });
      /* Zonen */
      s += '<rect data-z="stop" x="' + ml + '" width="' + iw + '" fill="var(--brick)" fill-opacity=".09"/>';
      s += '<rect data-z="ziel" x="' + ml + '" width="' + iw + '" fill="var(--moss)" fill-opacity=".09"/>';
      /* Spanne Hoch–Tief und Schlusskurs */
      var band = '';
      A.forEach(function (r, i) { if (r[5] != null && r[6] != null) band += 'M' + X(i).toFixed(1) + ' ' + Y(r[5]).toFixed(1) + 'V' + Y(r[6]).toFixed(1); });
      if (band) s += '<path d="' + band + '" stroke="var(--mut)" stroke-opacity=".35" stroke-width="1" fill="none"/>';
      s += '<path d="' + A.map(function (r, i) { return (i ? 'L' : 'M') + X(i).toFixed(1) + ' ' + Y(r[1]).toFixed(1); }).join('') + '" fill="none" stroke="var(--ink)" stroke-width="1.6" stroke-linejoin="round"/>';
      /* Linien */
      s += lineG('ein', 'var(--ink)', 'Einstieg', false) + lineG('stop', 'var(--brick)', 'Stop', true) + lineG('ziel', 'var(--moss)', 'Ziel', true);
      s += '</svg>';
      box.innerHTML = s;
      R('cap1').textContent = 'Schlusskurse und Tagesspanne, ' + dd(A[0][0]) + ' bis ' + dd(A[A.length - 1][0]);
      placeLines();
      var svg = box.querySelector('svg');
      svg.addEventListener('pointerdown', onDown);
      svg.addEventListener('keydown', onKey);
    }
    function lineG(k, col, name, movable) {
      var tagW = chartScale.W < 520 ? 62 : 74;
      return '<g data-l="' + k + '"><line x1="' + chartScale.ml + '" x2="' + (chartScale.W - tagW) + '" stroke="' + col + '" stroke-width="1.5"' + (k === 'ein' ? ' stroke-dasharray="5 4"' : '') + '/>' +
        '<rect x="' + (chartScale.W - tagW) + '" width="' + tagW + '" height="18" rx="2" fill="' + col + '"/>' +
        '<text x="' + (chartScale.W - tagW / 2) + '" font-size="11" font-weight="600" text-anchor="middle" fill="var(--pan)" class="num"></text>' +
        (movable ? '<rect class="mr-hit" data-h="' + k + '" tabindex="0" role="slider" aria-label="' + name + ' verschieben (Pfeiltasten)" x="0" width="' + chartScale.W + '" height="16" fill="transparent"/>' : '') +
        '</g>';
    }
    function placeLines() {
      var box = R('chart'), sc = chartScale; if (!sc || !box.querySelector('svg')) return;
      var Y = function (v) { return sc.mt + (sc.hi - v) / (sc.hi - sc.lo) * sc.ih; };
      ['ein', 'stop', 'ziel'].forEach(function (k) {
        var g = box.querySelector('[data-l="' + k + '"]'), v = S[k];
        if (!g) return;
        if (!(v > 0)) { g.style.display = 'none'; return; }
        g.style.display = '';
        var y = Math.max(sc.mt, Math.min(sc.mt + sc.ih, Y(v)));
        g.querySelector('line').setAttribute('y1', y.toFixed(1)); g.querySelector('line').setAttribute('y2', y.toFixed(1));
        var tg = g.querySelectorAll('rect')[0]; tg.setAttribute('y', (y - 9).toFixed(1));
        var tx = g.querySelector('text'); tx.setAttribute('y', (y + 4).toFixed(1)); tx.textContent = fp(v);
        var hit = g.querySelector('.mr-hit'); if (hit) { hit.setAttribute('y', (y - 8).toFixed(1)); hit.setAttribute('aria-valuenow', String(v)); hit.setAttribute('aria-valuetext', fp(v)); }
      });
      var ye = S.ein > 0 ? Y(S.ein) : null;
      ['stop', 'ziel'].forEach(function (k) {
        var z = box.querySelector('[data-z="' + k + '"]');
        if (!z) return;
        if (ye == null || !(S[k] > 0)) { z.setAttribute('height', 0); return; }
        var y2 = Math.max(sc.mt, Math.min(sc.mt + sc.ih, Y(S[k]))), y1 = Math.max(sc.mt, Math.min(sc.mt + sc.ih, ye));
        z.setAttribute('y', Math.min(y1, y2).toFixed(1)); z.setAttribute('height', Math.abs(y2 - y1).toFixed(1));
      });
    }
    function niceStep(x) { var p = Math.pow(10, Math.floor(Math.log10(x || 1))), n = x / p; return (n < 1.5 ? 1 : n < 3 ? 2 : n < 7 ? 5 : 10) * p; }
    function yToPrice(ev, svg) {
      var sc = chartScale, r = svg.getBoundingClientRect(), y = (ev.clientY - r.top) * sc.H / r.height;
      y = Math.max(sc.mt, Math.min(sc.mt + sc.ih, y));
      return sc.hi - (y - sc.mt) / sc.ih * (sc.hi - sc.lo);
    }
    function setLevel(k, v) {
      var s = sgn(), e = S.ein, minGap = (ATR || e * 0.01) * 0.05;
      if (k === 'stop') v = s > 0 ? Math.min(v, e - minGap) : Math.max(v, e + minGap);
      else v = s > 0 ? Math.max(v, e + minGap) : Math.min(v, e - minGap);
      S[k] = Math.max(v, 0.0001);
    }
    function onDown(ev) {
      var h = ev.target.closest && ev.target.closest('.mr-hit'); if (!h || !(S.ein > 0)) return;
      ev.preventDefault();
      var svg = ev.currentTarget; drag = { k: h.dataset.h, svg: svg, id: ev.pointerId };
      try { svg.setPointerCapture(ev.pointerId); } catch (e) { }
      svg.addEventListener('pointermove', onMove); svg.addEventListener('pointerup', onUp); svg.addEventListener('pointercancel', onUp);
    }
    function onMove(ev) { if (!drag) return; setLevel(drag.k, yToPrice(ev, drag.svg)); paint(); }
    function onUp() {
      if (!drag) return; var svg = drag.svg;
      svg.removeEventListener('pointermove', onMove); svg.removeEventListener('pointerup', onUp); svg.removeEventListener('pointercancel', onUp);
      drag = null; paint();
    }
    function onKey(ev) {
      var h = ev.target.closest && ev.target.closest('.mr-hit'); if (!h) return;
      if (ev.key !== 'ArrowUp' && ev.key !== 'ArrowDown') return;
      ev.preventDefault();
      var k = h.dataset.h, st = (ATR || S.ein * 0.01) * (ev.shiftKey ? 0.5 : 0.1);
      setLevel(k, S[k] + (ev.key === 'ArrowUp' ? st : -st)); paint();
      var nh = R('chart').querySelector('[data-h="' + k + '"]'); if (nh) nh.focus();
    }

    /* ---------- Wert wählen ---------- */
    function metaTxt() {
      var u = byT[S.tk] || {};
      return E(u.name || '') + (u.sector ? ' · ' + E(u.sector) : '') + (u.waehrung ? ' · ' + E(u.waehrung) : '') + (K ? ' · Schluss ' + fp(K[K.length - 1][1]) + ' ' + cur(u.waehrung) + ' am ' + dd(K[K.length - 1][0]) : '');
    }
    function selectTk(t, preset) {
      S.tk = t; inTk.value = t; closeSug();
      K = null; ATR = null; var tok = ++loadTok;
      R('meta').innerHTML = metaTxt();
      paint();
      kurse(t).then(function (k) {
        if (tok !== loadTok) return;
        loadTok = 0;
        K = k && k.length ? k : null;
        ATR = K ? atr14(K) : null;
        kStand = K ? K[K.length - 1][0] : '';
        var last = K ? K[K.length - 1][1] : null;
        if (preset) { S.ein = preset.ein; S.stop = preset.stop; S.ziel = preset.ziel; }
        else if (!(S.ein > 0) || preset === false) {
          S.ein = last;
          var un = ATR || (last ? last * 0.01 * 2 : null);
          if (last && un) { S.stop = last - sgn() * 2 * un; S.ziel = last + sgn() * 4 * un; }
        }
        R('meta').innerHTML = metaTxt();
        R('src').textContent = K ? 'Kurse: kurse/' + t + '.json (' + ((Q().kursquellen || []).filter(function (x) { return x.ticker === t; }).map(function (x) { return x.quelle; })[0] || 'Kursdatei des Desks') + '), Tagesschluss bis ' + dd(kStand) + '. ATR(14) nach Wilder aus Hoch, Tief und Vortagesschluss.' : '';
        paint();
      });
    }

    var sugIdx = -1, sugList = [];
    function closeSug() { sug.classList.remove('on'); inTk.setAttribute('aria-expanded', 'false'); sugIdx = -1; }
    function showSug() {
      var q = inTk.value.trim().toLowerCase();
      if (!q) { closeSug(); return; }
      var sc = [];
      U.forEach(function (u) {
        var t = u.ticker.toLowerCase(), n = (u.name || '').toLowerCase(), r = -1;
        if (t === q) r = 0; else if (t.indexOf(q) === 0) r = 1; else if (n.indexOf(q) === 0) r = 2; else if (n.indexOf(q) >= 0) r = 3; else if (t.indexOf(q) >= 0) r = 4; else if (u.isin && u.isin.toLowerCase() === q) r = 0;
        if (r >= 0) sc.push([r, u]);
      });
      sc.sort(function (a, b) { return a[0] - b[0] || a[1].ticker.localeCompare(b[1].ticker); });
      sugList = sc.slice(0, 8).map(function (x) { return x[1]; });
      if (!sugList.length) { sug.innerHTML = '<div style="cursor:default"><span class="mr-sub">Kein Treffer im Universum des Desks</span></div>'; sug.classList.add('on'); return; }
      sugIdx = 0;
      sug.innerHTML = sugList.map(function (u, i) { return '<div role="option" data-t="' + E(u.ticker) + '"' + (i === sugIdx ? ' class="act"' : '') + '><b>' + E(u.ticker) + '</b><span>' + E(u.name || '') + '</span><em>' + E((u.sector || '') + (u.waehrung ? ' · ' + u.waehrung : '')) + '</em></div>'; }).join('');
      sug.classList.add('on'); inTk.setAttribute('aria-expanded', 'true');
    }
    inTk.addEventListener('input', showSug);
    inTk.addEventListener('focus', function () { inTk.select(); });
    inTk.addEventListener('keydown', function (ev) {
      if (ev.key === 'ArrowDown' || ev.key === 'ArrowUp') {
        if (!sug.classList.contains('on')) { showSug(); return; }
        ev.preventDefault(); sugIdx = (sugIdx + (ev.key === 'ArrowDown' ? 1 : -1) + sugList.length) % sugList.length;
        sug.querySelectorAll('[data-t]').forEach(function (d, i) { d.classList.toggle('act', i === sugIdx); if (i === sugIdx) d.scrollIntoView({ block: 'nearest' }); });
      } else if (ev.key === 'Enter') {
        ev.preventDefault(); if (sugList[sugIdx]) { selectTk(sugList[sugIdx].ticker, false); inTk.blur(); }
      } else if (ev.key === 'Escape') { closeSug(); inTk.value = S.tk; inTk.blur(); }
    });
    inTk.addEventListener('blur', function () { setTimeout(function () { closeSug(); inTk.value = S.tk || ''; }, 120); });
    sug.addEventListener('mousedown', function (ev) { var d = ev.target.closest('[data-t]'); if (d) { ev.preventDefault(); selectTk(d.dataset.t, false); inTk.blur(); } });

    /* ---------- Ereignisse ---------- */
    numIn.forEach(function (i) {
      i.addEventListener('input', function () {
        var k = i.dataset.k, v = parseDe(i.value);
        if (v == null || v <= 0 || (k === 'risiko' && v > 100) || (k === 'maxpos' && v > 100)) { i.classList.add('mr-bad'); return; }
        if (k === 'ein' && S.ein > 0 && S.stop > 0 && S.ziel > 0) { /* Abstände mitnehmen, wenn der Einstieg wandert */
          var d = v - S.ein; S.stop += d; S.ziel += d;
        }
        S[k] = v; paint(i);
      });
      i.addEventListener('blur', function () { paint(); });
      i.addEventListener('keydown', function (ev) { if (ev.key === 'Enter') i.blur(); });
    });
    slStop.addEventListener('input', function () {
      var un = unit(); if (!un || !(S.ein > 0)) return;
      var crv = S.stop > 0 && S.ziel > 0 ? null : 2;
      S.stop = S.ein - sgn() * Number(slStop.value) * un;
      if (crv) S.ziel = S.ein + sgn() * crv * Math.abs(S.ein - S.stop);
      paint(slStop);
    });
    slZiel.addEventListener('input', function () {
      if (!(S.ein > 0) || !(S.stop > 0)) return;
      var r = Math.abs(S.ein - S.stop); if (!r) return;
      S.ziel = S.ein + sgn() * Number(slZiel.value) * r;
      paint(slZiel);
    });
    root.addEventListener('click', function (ev) {
      var b = ev.target.closest('button'); if (!b || !root.contains(b)) return;
      if (b.dataset.dir && b.dataset.dir !== S.dir) {
        S.dir = b.dataset.dir;
        if (S.ein > 0 && S.stop > 0) S.stop = 2 * S.ein - S.stop;
        if (S.ein > 0 && S.ziel > 0) S.ziel = 2 * S.ein - S.ziel;
        if (S.stop <= 0 || S.ziel <= 0) { var un = unit() || S.ein * 0.02; S.stop = S.ein - sgn() * 2 * un; S.ziel = S.ein + sgn() * 4 * un; }
        paint();
      } else if (b.dataset.a === 'reset') {
        S.kapital = VORGABE.kapital; S.risiko = VORGABE.risiko; S.maxpos = VORGABE.maxpos; paint();
      } else if (b.dataset.pick) {
        var p = papier.filter(function (x) { return x.id === b.dataset.pick; })[0]; if (!p) return;
        S.dir = 'long';
        selectTk(p.ticker, { ein: p.entry_px, stop: p.entry_px * (1 - p.stop_pct), ziel: p.entry_px * (1 + p.target_pct) });
      }
    });

    var ro = null, lastW = 0;
    if (window.ResizeObserver) {
      ro = new ResizeObserver(function () { var w = R('chart') && R('chart').clientWidth; if (w && Math.abs(w - lastW) > 8 && !drag) { lastW = w; drawChart(); } });
      ro.observe(root);
    }
    el.__mrCleanup = function () { if (ro) ro.disconnect(); loadTok = -1; };

    inTk.value = S.tk || '';
    var keep = S.ein > 0 && S.stop > 0 && S.ziel > 0;
    if (S.tk) selectTk(S.tk, keep ? { ein: S.ein, stop: S.stop, ziel: S.ziel } : false);
    else paint();
  }

  (window.deskMods = window.deskMods || {})['rechner'] = {
    titel: 'Positions- & Risikorechner',
    kurz: 'Stückzahl aus Kapital, Risiko je Idee und Stop – mit ATR, Chance/Risiko und ziehbaren Linien im Chart.',
    icon: 'scale',
    render: render
  };
})();
