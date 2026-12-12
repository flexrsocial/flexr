/* Siegel mit Livezähler für die Premium-Aktion (seit 12.12.2026).
 *
 * Die ersten N Konten, die die Prüfung bestehen, bekommen Premium für ein paar
 * Monate geschenkt (backend/app/promo.py). Dieses Skript zeigt den echten
 * Stand aus GET /api/billing/promo in jedem Element mit [data-promo-seal] und
 * fragt jede Minute neu, solange die Seite sichtbar ist.
 *
 * Varianten über den Attributwert:
 *   landing  - Landingpage (de/en), ganzes Siegel verlinkt zur Registrierung
 *   register - Registrierung in der Web-App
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
      eyebrow: 'Aktion · {months} Monate Premium gratis',
      count: 'Noch <b>{left}</b> von {total} Plätzen frei',
      one: 'Nur noch <b>1</b> Platz frei',
      fine: 'Für die ersten {total} Konten nach bestandener Prüfung. Endet automatisch – kein Abo, keine Kosten.',
      gate: 'Schließ deine Prüfung ab, solange Plätze frei sind. Das Premium endet nach {months} Monaten von selbst – kein Abo, keine Kosten.',
      aria: '{months} Monate Premium gratis: noch {left} von {total} Plätzen frei'
    },
    en: {
      eyebrow: 'Offer · {months} months Premium free',
      count: '<b>{left}</b> of {total} spots left',
      one: 'Only <b>1</b> spot left',
      fine: 'For the first {total} accounts that pass verification. Ends automatically – no subscription, no cost.',
      gate: 'Finish your verification while spots are left. Premium ends by itself after {months} months – no subscription, no cost.',
      aria: '{months} months Premium free: {left} of {total} spots left'
    }
  };

  var CSS = '' +
    '.promo-seal:empty{display:none}' +
    '.promo-seal{margin:18px 0 0;max-width:420px}' +
    '.promo-seal a,.promo-seal .ps-box{display:flex;gap:14px;align-items:center;text-decoration:none;color:inherit;' +
      'padding:12px 16px 12px 12px;border:1px solid rgba(199,255,74,.45);border-radius:14px;' +
      'background:linear-gradient(135deg,rgba(199,255,74,.12),rgba(199,255,74,.03));}' +
    '.promo-seal a:hover{border-color:#c7ff4a}' +
    '.promo-seal a:focus-visible{outline:2px solid #c7ff4a;outline-offset:3px}' +
    '.ps-badge{flex:0 0 auto;width:52px;height:52px;border-radius:50%;display:grid;place-items:center;' +
      'background:#c7ff4a;color:#121212;font-family:Oswald,sans-serif;font-weight:700;line-height:1;text-align:center;' +
      'box-shadow:0 0 0 3px rgba(199,255,74,.25);}' +
    '.ps-badge b{display:block;font-size:20px}' +
    '.ps-badge small{display:block;font-size:9px;letter-spacing:.08em;text-transform:uppercase;margin-top:2px}' +
    '.ps-body{min-width:0;flex:1}' +
    '.ps-eyebrow{font-family:Oswald,sans-serif;text-transform:uppercase;letter-spacing:.06em;font-size:12.5px;color:#c7ff4a}' +
    '.ps-count{font-size:15px;margin-top:2px}' +
    '.ps-count b{font-family:Oswald,sans-serif;font-size:18px;color:#c7ff4a}' +
    '.ps-live{display:inline-block;width:7px;height:7px;border-radius:50%;background:#c7ff4a;margin-right:7px;vertical-align:middle;' +
      'animation:psPulse 1.8s ease-in-out infinite}' +
    '@keyframes psPulse{0%,100%{opacity:1}50%{opacity:.25}}' +
    '@media (prefers-reduced-motion:reduce){.ps-live{animation:none}}' +
    '.ps-bar{height:5px;border-radius:3px;background:rgba(255,255,255,.1);margin:7px 0 6px;overflow:hidden}' +
    '.ps-bar i{display:block;height:100%;background:#c7ff4a;border-radius:3px;transition:width .6s ease}' +
    '.ps-fine{font-size:12px;line-height:1.4;color:rgba(237,233,226,.62)}';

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
      var left = Math.min(state.slots_left, state.slots_total);
      var vars = { left: left, total: state.slots_total, months: state.months };
      var pct = Math.max(2, Math.round(left / state.slots_total * 100));
      var variant = el.getAttribute('data-promo-seal');
      var count = left === 1 ? T.one : fill(T.count, vars);
      var inner =
        '<span class="ps-badge" aria-hidden="true"><span><b>' + state.months + '</b><small>' +
          (lang() === 'en' ? 'months' : 'Monate') + '</small></span></span>' +
        '<span class="ps-body">' +
          '<span class="ps-eyebrow" style="display:block">' + fill(T.eyebrow, vars) + '</span>' +
          '<span class="ps-count" style="display:block"><span class="ps-live" aria-hidden="true"></span>' + count + '</span>' +
          '<span class="ps-bar" style="display:block" aria-hidden="true"><i style="width:' + pct + '%"></i></span>' +
          '<span class="ps-fine" style="display:block">' + fill(variant === 'gate' ? T.gate : T.fine, vars) + '</span>' +
        '</span>';
      var aria = fill(T.aria, vars);
      if(variant === 'landing'){
        var href = lang() === 'en' ? '/app/?lang=en#registrieren' : '/app/#registrieren';
        el.innerHTML = '<a href="' + href + '" aria-label="' + aria + '">' + inner + '</a>';
      }else{
        el.innerHTML = '<div class="ps-box" role="status" aria-label="' + aria + '">' + inner + '</div>';
      }
    });
  }

  function load(){
    if(!document.querySelector('[data-promo-seal]')) return;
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

  function init(){
    injectStyle();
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
