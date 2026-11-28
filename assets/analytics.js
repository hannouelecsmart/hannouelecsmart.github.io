/* Analytics for the UAE edition. Nothing loads before the visitor accepts.
   No IDs = no analytics and no banner. Use IDs made for this site, not the Morocco site's.
   When you fill them, describe the services in data/legal/privacy.json too. */
(function () {
  'use strict';
  var GA_ID = '';
  var CLARITY_ID = '';
  if (!GA_ID && !CLARITY_ID) return;

  var KEY = 'se_consent_v1';
  var T = {
    en: ['May we use analytics to see how this site is used? You can refuse.', 'Accept', 'Refuse'],
    fr: ['Pouvons-nous mesurer l\u2019usage du site ? Vous pouvez refuser.', 'Accepter', 'Refuser'],
    ar: ['هل تسمح بقياس استخدام الموقع؟ يمكنك الرفض.', 'موافق', 'رفض']
  };
  function get() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function set(v) { try { localStorage.setItem(KEY, v); } catch (e) { /* private mode */ } }
  function script(src) { var s = document.createElement('script'); s.async = true; s.src = src; document.head.appendChild(s); }
  function start() {
    if (GA_ID) {
      window.dataLayer = window.dataLayer || [];
      window.gtag = function () { window.dataLayer.push(arguments); };
      window.gtag('js', new Date()); window.gtag('config', GA_ID);
      script('https://www.googletagmanager.com/gtag/js?id=' + GA_ID);
    }
    if (CLARITY_ID) {
      window.clarity = window.clarity || function () { (window.clarity.q = window.clarity.q || []).push(arguments); };
      script('https://www.clarity.ms/tag/' + CLARITY_ID);
    }
  }
  var t = T[document.documentElement.lang] || T.en, bar = null;
  function ask() {
    if (bar) return;
    bar = document.createElement('div');
    bar.setAttribute('role', 'region');
    bar.style.cssText = 'position:fixed;inset-inline:16px;inset-block-end:16px;z-index:9999;max-width:520px;margin-inline:auto;padding:16px;border-radius:12px;background:#17181a;color:#fff;font:15px/1.5 inherit;display:flex;flex-wrap:wrap;gap:12px;align-items:center';
    var p = document.createElement('p'); p.textContent = t[0]; p.style.cssText = 'margin:0;flex:1 1 240px'; bar.appendChild(p);
    [['no', t[2]], ['yes', t[1]]].forEach(function (b) {
      var k = document.createElement('button'); k.type = 'button'; k.textContent = b[1];
      k.style.cssText = 'min-height:44px;padding:0 18px;border-radius:8px;border:1px solid #fff;background:transparent;color:#fff;cursor:pointer';
      k.addEventListener('click', function () {
        var was = get(); set(b[0]); bar.remove(); bar = null;
        if (b[0] === 'yes' && was !== 'yes') start();
        else if (b[0] === 'no' && was === 'yes') location.reload();
      });
      bar.appendChild(k);
    });
    document.body.appendChild(bar);
  }
  document.addEventListener('click', function (e) {   // withdraw or change the choice at any time
    if (e.target.closest && e.target.closest('[data-consent]')) ask();
  });
  if (get() === 'yes') start(); else if (get() !== 'no') ask();
})();
