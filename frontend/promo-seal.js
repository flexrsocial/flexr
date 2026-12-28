/* Siegel mit Livezähler für die Premium-Aktion (seit 12.12.2026).
 *
 * Die ersten N Konten, die die Prüfung bestehen, bekommen Premium für ein paar
 * Monate geschenkt (backend/app/promo.py). Dieses Skript zeigt den echten
 * Stand aus GET /api/billing/promo in jedem Element mit [data-promo-seal] und
 * fragt jede Minute neu, solange die Seite sichtbar ist.
 *
 * Varianten über den Attributwert:
 *   landing  - Landingpage (de/en) über den Profilkarten, verlinkt zur Registrierung
 *   side     - Web-App, linke Textspalte (nur ausgeloggt sichtbar), verlinkt
 *   gate     - Freischalt-Bildschirm (Prüfung noch nicht bestanden)
 *
 * Läuft die Aktion nicht (alle Plätze weg, PROMO_PREMIUM_SLOTS=0, Premium
 * aus) oder ist die API nicht erreichbar, bleibt das Element leer und damit
 * unsichtbar (.promo-seal:empty). Das hidden-Attribut fasst das Skript nicht
 * an - die Web-App blendet die Registrierungs-Einleitung darüber aus.
 */
(function(){
  'use strict';

  var TEXT = {
    de: {
      ring: 'Premium gratis · nur {total} Plätze · ',
      months: 'Monate',
      label: 'Plätze frei',
      labelOne: 'Platz frei',
      live: 'live',
      fine: 'Für die ersten {total} Konten nach bestandener Prüfung. Endet automatisch – kein Abo, keine Kosten.',
      gate: 'Schließ deine Prüfung ab, solange Plätze frei sind. Das Premium endet nach {months} Monaten von selbst – kein Abo, keine Kosten.',
      cta: 'Platz sichern',
      aria: '{months} Monate Premium gratis: noch {left} von {total} Plätzen frei'
    },
    en: {
      ring: 'Premium free · only {total} spots · ',
      months: 'months',
      label: 'spots left',
      labelOne: 'spot left',
      live: 'live',
      fine: 'For the first {total} accounts that pass verification. Ends automatically – no subscription, no cost.',
      gate: 'Finish your verification while spots are left. Premium ends by itself after {months} months – no subscription, no cost.',
      cta: 'Claim your spot',
      aria: '{months} months Premium free: {left} of {total} spots left'
    }
  };

  /* Gestaltung (DESIGN.md): Ein runder Lime-Stempel mit gewelltem Rand und
     umlaufender Schrift ("gratis" ist bei uns Lime) klebt schraeg auf einer
     flachen dunklen Karte. Die Restzahl steht gross in Oswald, der Stand als
     Reihe aus 20 Strichen (frei = Kreide, vergeben = Stahl); Orange nur fuer die Aktion.
     Keine Verlaeufe, kein Leuchten, keine Eyebrow-Zeile. */
  var CSS = '' +
    '.promo-seal:empty{display:none}' +
    '.promo-seal{display:block;max-width:360px}' +
    '.ps-card{position:relative;display:block;text-decoration:none;color:#ede9e2;background:#1c1c1c;' +
      'border:1px solid rgba(255,255,255,.1);border-radius:20px;padding:16px 18px 15px 18px;' +
      'box-shadow:0 18px 36px rgba(0,0,0,.4);transition:transform .3s ease,border-color .2s ease}' +
    '@media (hover:hover){a.ps-card:hover{border-color:rgba(255,90,31,.55)}}' +
    'a.ps-card:focus-visible{outline:2px solid #c7ff4a;outline-offset:3px}' +
    '.ps-tilt .ps-card{transform:rotate(-1.5deg)}' +
    '@media (hover:hover){.ps-tilt a.ps-card:hover{transform:rotate(0) translateY(-2px)}}' +
    '.ps-head{display:flex;align-items:center;gap:14px}' +
    '.ps-stamp{flex:0 0 auto;width:104px;height:104px;transform:rotate(-10deg);margin:-4px 0 -4px -4px}' +
    '.ps-tilt .ps-stamp{width:132px;height:132px;margin:-46px 0 -10px -36px}' +
    '.ps-stamp svg{display:block;width:100%;height:100%;overflow:visible}' +
    '.ps-ring{transform-origin:60px 60px;animation:psSpin 40s linear infinite}' +
    '@keyframes psSpin{to{transform:rotate(360deg)}}' +
    '.ps-num{display:block;font-family:Oswald,sans-serif;font-weight:700;line-height:.9;letter-spacing:.01em}' +
    '.ps-num b{font-size:54px;font-weight:700}' +
    '.ps-num span{font-size:20px;color:#a8a49b;margin-left:3px}' +
    '.ps-label{display:flex;align-items:center;gap:7px;margin-top:6px;font-family:Oswald,sans-serif;' +
      'text-transform:uppercase;letter-spacing:.08em;font-size:13px;color:#ede9e2}' +
    '.ps-label em{font-style:normal;color:#c7ff4a}' +
    '.ps-dot{width:8px;height:8px;border-radius:50%;background:#c7ff4a;animation:psPulse 1.6s ease-in-out infinite}' +
    '@keyframes psPulse{0%,100%{opacity:1}50%{opacity:.25}}' +
    '@media (prefers-reduced-motion:reduce){.ps-ring,.ps-dot{animation:none}.ps-card{transition:none}}' +
    '.ps-ticks{display:flex;gap:4px;margin:14px 0 10px}' +
    '.ps-ticks i{flex:1;height:14px;border-radius:4px;background:#3a3a3a}' +
    '.ps-ticks i.on{background:#ede9e2}' +
    '.ps-fine{display:block;font-size:12px;line-height:1.45;color:#a8a49b}' +
    '.ps-cta{display:inline-block;margin-top:10px;font-family:Oswald,sans-serif;font-weight:600;font-size:14px;' +
      'letter-spacing:.08em;text-transform:uppercase;color:#ff5a1f}' +
    '@media (hover:hover){a.ps-card:hover .ps-cta{color:#ff7a45}}';

  /* Stempel als SVG: gewellter Rand (18 Wellen), umlaufende Schrift auf einem
     Kreis, in der Mitte die Monate. Die Schrift dreht sich langsam. */
  function stamp(T, vars){
    var n = 18, pts = [], i, a, r;
    for(i = 0; i <= 180; i++){
      a = i / 180 * Math.PI * 2;
      r = 57 + 2.6 * Math.cos(a * n);
      pts.push((60 + r * Math.cos(a)).toFixed(2) + ' ' + (60 + r * Math.sin(a)).toFixed(2));
    }
    var ring = fill(T.ring, vars).toUpperCase();
    var id = 'psr' + Math.random().toString(36).slice(2, 8);
    return '<span class="ps-stamp" aria-hidden="true"><svg viewBox="0 0 120 120">' +
      '<path d="M' + pts.join(' L') + 'Z" fill="#c7ff4a"/>' +
      '<circle cx="60" cy="60" r="33" fill="none" stroke="#191008" stroke-opacity=".35" stroke-width="1"/>' +
      '<defs><path id="' + id + '" d="M60 60 m-44 0 a44 44 0 1 1 88 0 a44 44 0 1 1 -88 0"/></defs>' +
      '<g class="ps-ring"><text fill="#191008" font-family="Oswald,sans-serif" font-weight="600" font-size="11" letter-spacing="1">' +
        '<textPath href="#' + id + '" textLength="274" lengthAdjust="spacing">' + ring + '</textPath></text></g>' +
      '<text x="60" y="66" text-anchor="middle" fill="#191008" font-family="Oswald,sans-serif" font-weight="700" font-size="38">' + vars.months + '</text>' +
      '<text x="60" y="80" text-anchor="middle" fill="#191008" font-family="Oswald,sans-serif" font-weight="600" font-size="9.5" letter-spacing="1.4">' + T.months.toUpperCase() + '</text>' +
    '</svg></span>';
  }

  var state = null;          // letzte Antwort der API
  var timer = null;

  function lang(){
    if(window.FlexrI18n && FlexrI18n.current) return FlexrI18n.current() === 'en' ? 'en' : 'de';
    return (document.documentElement.getAttribute('lang') || 'de').indexOf('en') === 0 ? 'en' : 'de';
  }

  function fill(text, vars){
    return text.replace(/\{(\w+)\}/g, function(all, k){ return vars[k] !== undefined ? vars[k] : all; });
  }

  function injectStyle(){
    if(document.getElementById('promo-seal-css')) return;
    var st = document.createElement('style');
    st.id = 'promo-seal-css';
    st.textContent = CSS;
    document.head.appendChild(st);
  }

  function render(){
    var els = document.querySelectorAll('[data-promo-seal]');
    if(!els.length) return;
    var on = state && state.active && state.slots_left > 0 && state.slots_total > 0;
    var T = TEXT[lang()];
    els.forEach(function(el){
      if(!on){ el.innerHTML = ''; return; }
      // Die drei Werte kommen aus der API und landen weiter unten in
      // innerHTML und in einem aria-label. Heute liefert backend/app/promo.py
      // dort ganze Zahlen, aber darauf verlaesst sich hier nichts: Number()
      // macht aus allem anderen NaN statt Markup, das aus dem Attribut
      // ausbrechen koennte.
      var total = Number(state.slots_total) || 0;
      var left = Math.min(Number(state.slots_left) || 0, total);
      var vars = { left: left, total: total, months: Number(state.months) || 0 };
      var variant = el.getAttribute('data-promo-seal');
      var linked = variant === 'landing' || variant === 'side';
      el.classList.toggle('ps-tilt', linked);
      var on20 = Math.max(1, Math.ceil(left / total * 20));
      var ticks = '';
      for(var k = 0; k < 20; k++) ticks += '<i' + (k < on20 ? ' class="on"' : '') + '></i>';
      var inner =
        '<span class="ps-head">' + stamp(T, vars) +
          '<span><span class="ps-num"><b>' + left + '</b><span>/' + total + '</span></span>' +
          '<span class="ps-label"><span class="ps-dot" aria-hidden="true"></span>' +
            (left === 1 ? T.labelOne : T.label) + ' · <em>' + T.live + '</em></span></span>' +
        '</span>' +
        '<span class="ps-ticks" aria-hidden="true">' + ticks + '</span>' +
        '<span class="ps-fine">' + fill(variant === 'gate' ? T.gate : T.fine, vars) + '</span>' +
        (linked ? '<span class="ps-cta" aria-hidden="true">' + T.cta + ' →</span>' : '');
      var aria = fill(T.aria, vars);
      if(linked){
        var href = lang() === 'en' ? '/app/?lang=en#registrieren' : '/app/#registrieren';
        el.innerHTML = '<a class="ps-card" href="' + href + '" aria-label="' + aria + '">' + inner + '</a>';
      }else{
        el.innerHTML = '<div class="ps-card" role="status" aria-label="' + aria + '">' + inner + '</div>';
      }
    });
  }

  function load(){
    if(!document.querySelector('[data-promo-seal]')) return;
    // Ist die Aktion vorbei, hat stop() schon den Takt abgestellt. Ohne diese
    // Zeile fragte jedes Zurueckkommen auf den Tab trotzdem wieder nach.
    if(state && !state.active) return;
    fetch('/api/billing/promo', { credentials: 'omit', headers: { 'Accept': 'application/json' } })
      .then(function(r){ return r.ok ? r.json() : null; })
      .then(function(data){
        if(!data) return;
        var changed = !state || state.slots_left !== data.slots_left || state.active !== data.active;
        state = data;
        if(changed) render();
        if(!data.active) stop();   // Aktion vorbei - nicht weiter fragen
      })
      .catch(function(){ /* offline: Siegel bleibt wie es ist */ });
  }

  function start(){
    if(timer || (state && !state.active)) return;
    timer = setInterval(load, 60000);
  }
  function stop(){ if(timer){ clearInterval(timer); timer = null; } }

  /* Web-App: Der Link zeigt auf /app/#registrieren - auf derselben Seite
     aendert das nur den Hash, und die App wertet ihn nur beim Laden aus.
     Deshalb hier direkt den Reiter "Registrieren" oeffnen (derselbe Knopf
     wie oben in der Karte) und am Handy zum Formular scrollen. */
  function openRegister(e){
    var link = e.target.closest && e.target.closest('[data-promo-seal="side"] a.ps-card');
    if(!link) return;
    var tab = document.getElementById('btnGoRegister');
    if(!tab) return;   // ausserhalb der Web-App: normaler Link
    e.preventDefault();
    tab.click();
    // Erst nach dem Bildschirmwechsel scrollen: showScreen() springt selbst
    // nach oben und wuerde ein sofortiges Scrollen wieder aufheben.
    setTimeout(function(){
      var screen = document.getElementById('screen-onboard');
      if(screen && screen.getBoundingClientRect().top > window.innerHeight * 0.6){
        var ruhig = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
        screen.scrollIntoView({ behavior: ruhig ? 'auto' : 'smooth', block: 'start' });
      }
    }, 80);
  }

  function init(){
    injectStyle();
    document.addEventListener('click', openRegister);
    load();
    start();
    document.addEventListener('visibilitychange', function(){
      if(document.hidden){ stop(); } else { load(); start(); }
    });
    if(window.FlexrI18n && FlexrI18n.onChange) FlexrI18n.onChange(render);
  }

  if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
