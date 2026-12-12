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
      eyebrow: 'Aktion · nur {total} Plätze',
      live: 'Live',
      head: '{months} Monate Premium gratis',
      count: 'Noch <b>{left}</b> von {total} Plätzen frei',
      one: 'Nur noch <b>1</b> Platz frei',
      fine: 'Für die ersten {total} Konten nach bestandener Prüfung. Endet automatisch – kein Abo, keine Kosten.',
      gate: 'Schließ deine Prüfung ab, solange Plätze frei sind. Das Premium endet nach {months} Monaten von selbst – kein Abo, keine Kosten.',
      cta: 'Platz sichern',
      aria: '{months} Monate Premium gratis: noch {left} von {total} Plätzen frei'
    },
    en: {
      eyebrow: 'Offer · only {total} spots',
      live: 'Live',
      head: '{months} months Premium free',
      count: '<b>{left}</b> of {total} spots left',
      one: 'Only <b>1</b> spot left',
      fine: 'For the first {total} accounts that pass verification. Ends automatically – no subscription, no cost.',
      gate: 'Finish your verification while spots are left. Premium ends by itself after {months} months – no subscription, no cost.',
      cta: 'Claim your spot',
      aria: '{months} months Premium free: {left} of {total} spots left'
    }
  };

  /* Vollflaechig im Marken-Orange (DESIGN.md Punkt 3: eine Markenfarbe,
     vollflaechig statt Verlauf), dunkle Schrift wie auf den orangen Knoepfen.
     Auf der Landingpage und in der Web-App-Spalte leicht schraeg wie ein
     Aufkleber, passend zu den gedrehten Profilkarten. */
  var CSS = '' +
    '.promo-seal:empty{display:none}' +
    '.promo-seal{display:block;max-width:360px}' +
    '.ps-card{position:relative;display:block;text-decoration:none;color:#191008;background:#ff5a1f;' +
      'border-radius:16px;padding:13px 16px 14px;box-shadow:0 14px 30px rgba(0,0,0,.38);' +
      'transition:transform .25s ease,background-color .2s ease}' +
    '.ps-tilt .ps-card{transform:rotate(-2.5deg)}' +
    'a.ps-card:hover{background:#ff7a45}' +
    '.ps-tilt a.ps-card:hover{transform:rotate(-1deg) translateY(-2px)}' +
    'a.ps-card:focus-visible{outline:2px solid #ede9e2;outline-offset:3px}' +
    '.ps-top{display:flex;justify-content:space-between;align-items:center;gap:10px;' +
      'font-family:Oswald,sans-serif;font-size:11.5px;letter-spacing:.16em;text-transform:uppercase;font-weight:600}' +
    '.ps-live{display:inline-flex;align-items:center;gap:6px;white-space:nowrap}' +
    '.ps-dot{width:7px;height:7px;border-radius:50%;background:#191008;animation:psPulse 1.6s ease-in-out infinite}' +
    '@keyframes psPulse{0%,100%{opacity:1}50%{opacity:.2}}' +
    '@media (prefers-reduced-motion:reduce){.ps-dot{animation:none}.ps-card{transition:none}}' +
    '.ps-head{display:block;font-family:Oswald,sans-serif;font-weight:700;text-transform:uppercase;' +
      'font-size:25px;line-height:1.05;letter-spacing:.02em;margin:7px 0 6px}' +
    '.ps-count{display:block;font-size:14.5px;font-weight:600}' +
    '.ps-count b{font-family:Oswald,sans-serif;font-size:30px;line-height:1;font-weight:700;vertical-align:-3px;margin:0 1px}' +
    '.ps-bar{display:block;height:6px;border-radius:3px;background:rgba(25,16,8,.2);margin:9px 0 8px;overflow:hidden}' +
    '.ps-bar i{display:block;height:100%;background:#191008;border-radius:3px;transition:width .6s ease}' +
    '.ps-fine{display:block;font-size:12px;line-height:1.4;color:rgba(25,16,8,.8)}' +
    '.ps-cta{display:inline-block;margin-top:9px;font-family:Oswald,sans-serif;font-weight:700;font-size:13px;' +
      'letter-spacing:.1em;text-transform:uppercase;border-bottom:2px solid #191008;padding-bottom:1px}';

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
      var linked = variant === 'landing' || variant === 'side';
      el.classList.toggle('ps-tilt', linked);
      var count = left === 1 ? T.one : fill(T.count, vars);
      var inner =
        '<span class="ps-top"><span>' + fill(T.eyebrow, vars) + '</span>' +
          '<span class="ps-live"><span class="ps-dot" aria-hidden="true"></span>' + T.live + '</span></span>' +
        '<span class="ps-head">' + fill(T.head, vars) + '</span>' +
        '<span class="ps-count">' + count + '</span>' +
        '<span class="ps-bar" aria-hidden="true"><i style="width:' + pct + '%"></i></span>' +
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
