/* Find Your Solution — multi-step wizard modal.
   Self-contained: opens via [data-trigger="find-solution"] or
   [data-i18n="spa_cta_book_visit"] (the existing About-section button).
   Loads the page language's dictionary when it opens (SE.locale), so it
   always speaks the page language.
   Language, dictionaries, the WhatsApp link, the DOM builder and the modal
   shell come from assets/site-core.js (SE). */
(function () {
  'use strict';

  const el = SE.el;

  // ---------- Translation helper ----------
  // `dict` is loaded in open(); before that SE.msg uses the page's dictionary.
  let dict = null;
  function t(key, fallback) {
    return SE.msg(key, fallback, dict);
  }

  // ---------- State ----------
  function freshState() {
    return {
      buildingType: null,        // string
      services: [],              // ['smart_home','electrical','cameras','network']
      smartHome: [],             // sub-controls
      electrical: null,          // single select
      cameras: [],               // sub-equipment
      cameraCount: null,         // '1-2' | '3-5' | '6+'
      network: [],               // sub-issues
      networkOther: '',          // free text
      projectStage: null,        // single select
      city: '',
      name: '',
      budget: null
    };
  }
  let state = freshState();
  let stepSequence = [];
  let currentIndex = 0;
  let modal = null;     // SE.modal handle while the wizard is open
  let modalEl = null;   // its root element

  // ---------- Icon registry (Lucide + Tabler SVG, both MIT) ----------
  // SVG strings use stroke="currentColor" so .fs-option-icon CSS controls
  // color (orange normally, dark-orange when fs-selected). Each option
  // also keeps an `emoji` field used by the summary list and the WhatsApp
  // text message — contexts where SVG is not useful.
  function svg(content) {
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + content + '</svg>';
  }
  function dot(color) {
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="' + color + '" aria-hidden="true"><circle cx="12" cy="12" r="6"/></svg>';
  }
  const ICONS = {
    home:        svg('<path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/>'),
    building:    svg('<path d="M6 22V4a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v18Z"/><path d="M6 12H4a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2h2"/><path d="M18 9h2a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2h-2"/><path d="M10 6h4"/><path d="M10 10h4"/><path d="M10 14h4"/><path d="M10 18h4"/>'),
    store:       svg('<path d="M15 21v-5a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v5"/><path d="M17.774 10.31a1.12 1.12 0 0 0-1.549 0 2.5 2.5 0 0 1-3.451 0 1.12 1.12 0 0 0-1.548 0 2.5 2.5 0 0 1-3.452 0 1.12 1.12 0 0 0-1.549 0 2.5 2.5 0 0 1-3.77-3.248l2.889-4.184A2 2 0 0 1 7 2h10a2 2 0 0 1 1.653.873l2.895 4.192a2.5 2.5 0 0 1-3.774 3.244"/><path d="M4 10.95V19a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8.05"/>'),
    briefcase:   svg('<rect width="20" height="14" x="2" y="7" rx="2" ry="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/>'),
    utensils:    svg('<path d="m16 2-2.3 2.3a3 3 0 0 0 0 4.2l1.8 1.8a3 3 0 0 0 4.2 0L22 8"/><path d="M15 15 3.3 3.3a4.2 4.2 0 0 0 0 6l7.3 7.3c.7.7 2 .7 2.8 0L15 15Zm0 0 7 7"/><path d="m2.1 21.8 6.4-6.3"/><path d="m19 5-7 7"/>'),
    sprout:      svg('<path d="M14 9.536V7a4 4 0 0 1 4-4h1.5a.5.5 0 0 1 .5.5V5a4 4 0 0 1-4 4 4 4 0 0 0-4 4c0 2 1 3 1 5a5 5 0 0 1-1 3"/><path d="M4 9a5 5 0 0 1 8 4 5 5 0 0 1-8-4"/><path d="M5 21h14"/>'),
    helpCircle:  svg('<circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><path d="M12 17h.01"/>'),
    zap:         svg('<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>'),
    shieldCheck: svg('<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>'),
    wifi:        svg('<path d="M5 13a10 10 0 0 1 14 0"/><path d="M8.5 16.5a5 5 0 0 1 7 0"/><path d="M2 8.82a15 15 0 0 1 20 0"/><line x1="12" x2="12.01" y1="20" y2="20"/>'),
    lightbulb:   svg('<path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/>'),
    thermometer: svg('<path d="M14 4v10.54a4 4 0 1 1-4 0V4a2 2 0 0 1 4 0Z"/>'),
    blinds:      svg('<path d="M3 3h18"/><path d="M20 7H8"/><path d="M20 11H8"/><path d="M10 19h10"/><path d="M8 15h12"/><path d="M4 3v14"/><circle cx="4" cy="19" r="2"/>'),
    volume:      svg('<path d="M11 4.702a.705.705 0 0 0-1.203-.498L6.413 7.587A1.4 1.4 0 0 1 5.416 8H3a1 1 0 0 0-1 1v6a1 1 0 0 0 1 1h2.416a1.4 1.4 0 0 1 .997.413l3.383 3.384A.705.705 0 0 0 11 19.298z"/><path d="M16 9a5 5 0 0 1 0 6"/><path d="M19.364 18.364a9 9 0 0 0 0-12.728"/>'),
    film:        svg('<rect width="18" height="18" x="3" y="3" rx="2"/><path d="M7 3v18"/><path d="M3 7.5h4"/><path d="M3 12h18"/><path d="M3 16.5h4"/><path d="M17 3v18"/><path d="M17 7.5h4"/><path d="M17 16.5h4"/>'),
    mic:         svg('<rect x="9" y="2" width="6" height="13" rx="3"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" x2="12" y1="19" y2="22"/>'),
    plug:        svg('<path d="M12 22v-5"/><path d="M15 8V2"/><path d="M17 8a1 1 0 0 1 1 1v4a4 4 0 0 1-4 4h-4a4 4 0 0 1-4-4V9a1 1 0 0 1 1-1z"/><path d="M9 8V2"/>'),
    hammer:      svg('<path d="m15 12-9.373 9.373a1 1 0 0 1-3.001-3L12 9"/><path d="m18 15 4-4"/><path d="m21.5 11.5-1.914-1.914A2 2 0 0 1 19 8.172v-.344a2 2 0 0 0-.586-1.414l-1.657-1.657A6 6 0 0 0 12.516 3H9l1.243 1.243A6 6 0 0 1 12 8.485V10l2 2h1.172a2 2 0 0 1 1.414.586L18.5 14.5"/>'),
    wrench:      svg('<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.106-3.105c.32-.322.863-.22.983.218a6 6 0 0 1-8.259 7.057l-7.91 7.91a1 1 0 0 1-2.999-3l7.91-7.91a6 6 0 0 1 7.057-8.259c.438.12.54.662.219.984z"/>'),
    paintRoller: svg('<rect width="16" height="6" x="2" y="2" rx="2"/><path d="M10 16v-2a2 2 0 0 1 2-2h8a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2"/><rect width="4" height="6" x="8" y="16" rx="1"/>'),
    lifeBuoy:    svg('<circle cx="12" cy="12" r="10"/><path d="m4.93 4.93 4.24 4.24"/><path d="m14.83 9.17 4.24-4.24"/><path d="m14.83 14.83 4.24 4.24"/><path d="m9.17 14.83-4.24 4.24"/><circle cx="12" cy="12" r="4"/>'),
    panel:       svg('<rect width="18" height="18" x="3" y="3" rx="2" ry="2"/><line x1="3" x2="21" y1="9" y2="9"/>'),
    // Tabler device-cctv — ceiling/dome IP camera shape (good for indoor)
    camera:      svg('<path d="M3 4a1 1 0 0 1 1 -1h16a1 1 0 0 1 1 1v2a1 1 0 0 1 -1 1h-16a1 1 0 0 1 -1 -1l0 -2"/><path d="M8 14a4 4 0 1 0 8 0a4 4 0 1 0 -8 0"/><path d="M19 7v7a7 7 0 0 1 -14 0v-7"/><path d="M12 14l.01 0"/>'),
    // Lucide cctv — wall-mounted security camera with bracket (clearly outdoor)
    cctv:        svg('<path d="M16.75 12h3.632a1 1 0 0 1 .894 1.447l-2.034 4.069a1 1 0 0 1-1.708.134l-2.124-2.97"/><path d="M17.106 9.053a1 1 0 0 1 .447 1.341l-3.106 6.211a1 1 0 0 1-1.342.447L3.61 12.3a2.92 2.92 0 0 1-1.3-3.91L3.69 5.6a2.92 2.92 0 0 1 3.92-1.3z"/><path d="M2 19h3.76a2 2 0 0 0 1.8-1.1L9 15"/><path d="M2 21v-4"/><path d="M7 9h.01"/>'),
    // Lucide house-wifi — house with Wi-Fi arcs inside, unmistakable smart-home semantic
    smartHome:   svg('<path d="M9.5 13.866a4 4 0 0 1 5 .01"/><path d="M12 17h.01"/><path d="M3 10a2 2 0 0 1 .709-1.528l7-6a2 2 0 0 1 2.582 0l7 6A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M7 10.754a8 8 0 0 1 10 0"/>'),
    bell:        svg('<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/>'),
    lock:        svg('<rect width="18" height="11" x="3" y="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>'),
    siren:       svg('<path d="M7 18v-6a5 5 0 1 1 10 0v6"/><path d="M5 21a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-1a2 2 0 0 0-2-2H7a2 2 0 0 0-2 2z"/><path d="M21 12h1"/><path d="M18.5 4.5 18 5"/><path d="M2 12h1"/><path d="M12 2v1"/><path d="m4.929 4.929.707.707"/><path d="M12 12v6"/>'),
    signalLow:   svg('<path d="M2 20h.01"/><path d="M7 20v-4"/>'),
    wifiOff:     svg('<path d="M12 20h.01"/><path d="M8.5 16.429a5 5 0 0 1 7 0"/><path d="M5 12.859a10 10 0 0 1 5.17-2.69"/><path d="M19 12.859a10 10 0 0 0-2.007-1.523"/><path d="M2 8.82a15 15 0 0 1 4.177-2.643"/><path d="M22 8.82a15 15 0 0 0-11.288-3.764"/><path d="m2 2 20 20"/>'),
    turtle:      svg('<path d="m12 10 2 4v3a1 1 0 0 0 1 1h2a1 1 0 0 0 1-1v-3a8 8 0 1 0-16 0v3a1 1 0 0 0 1 1h2a1 1 0 0 0 1-1v-3l2-4h4Z"/><path d="M4.82 7.9 8 10"/><path d="M15.18 7.9 12 10"/><path d="M16.93 10H20a2 2 0 0 1 0 4H2"/>'),
    plusCircle:  svg('<circle cx="12" cy="12" r="10"/><path d="M8 12h8"/><path d="M12 8v8"/>'),
    hardHat:     svg('<path d="M10 10V5a1 1 0 0 1 1-1h2a1 1 0 0 1 1 1v5"/><path d="M14 6a6 6 0 0 1 6 6v3"/><path d="M4 15v-3a6 6 0 0 1 6-6"/><rect x="2" y="15" width="20" height="4" rx="1"/>'),
    checkCircle: svg('<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>'),
    calendar:    svg('<rect width="18" height="18" x="3" y="4" rx="2" ry="2"/><line x1="16" x2="16" y1="2" y2="6"/><line x1="8" x2="8" y1="2" y2="6"/><line x1="3" x2="21" y1="10" y2="10"/>'),
    dotGreen:    dot('#10b981'),
    dotYellow:   dot('#f59e0b'),
    dotRed:      dot('#ef4444')
  };

  // Keys of the footer (design D): "next" carries the arrow; the summary's "send" the WhatsApp mark.
  const ARROW = '<svg class="fs-arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>';
  // Planner mode: with a consultation contact the footer key sends the brief on WhatsApp and a second
  // key copies it; without one the footer key only copies.
  const COPY_ONLY = SE.planner && !SE.contact;
  const COPY_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" width="20" height="20" aria-hidden="true"><rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v1"/></svg>';
  const WA_SVG = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.47 14.38c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.08-.3-.15-1.26-.46-2.39-1.48-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.6.13-.14.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.2-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48s1.07 2.88 1.21 3.07c.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.22 1.36.19 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35M12.05 21.79h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.86 9.86 0 0 1-1.51-5.26c0-5.45 4.44-9.88 9.89-9.88 2.64 0 5.12 1.03 6.99 2.9a9.83 9.83 0 0 1 2.89 6.99c0 5.45-4.44 9.88-9.88 9.88m8.41-18.3A11.82 11.82 0 0 0 12.05 0C5.5 0 .16 5.34.16 11.89c0 2.1.55 4.14 1.59 5.95L.06 24l6.3-1.65a11.88 11.88 0 0 0 5.68 1.45h.01c6.55 0 11.89-5.34 11.89-11.89 0-3.18-1.24-6.17-3.48-8.41z"/></svg>';

  // ---------- Configuration ----------
  const BUILDING_TYPES = [
    { id: 'villa',      icon: ICONS.home,        emoji: '🏡', label: 'wizard_b_villa' },
    { id: 'apartment',  icon: ICONS.building,    emoji: '🏢', label: 'wizard_b_apartment' },
    { id: 'shop',       icon: ICONS.store,       emoji: '🏬', label: 'wizard_b_shop' },
    { id: 'office',     icon: ICONS.briefcase,   emoji: '🏤', label: 'wizard_b_office' },
    { id: 'restaurant', icon: ICONS.utensils,    emoji: '🍽️', label: 'wizard_b_restaurant' },
    { id: 'farm',       icon: ICONS.sprout,      emoji: '🌾', label: 'wizard_b_farm' },
    { id: 'other',      icon: ICONS.helpCircle,  emoji: '🏗️', label: 'wizard_b_other' }
  ];

  const SERVICES = [
    { id: 'smart_home', icon: ICONS.smartHome,   emoji: '🏠', label: 'wizard_s_smart_home' },
    { id: 'electrical', icon: ICONS.zap,         emoji: '⚡', label: 'wizard_s_electrical' },
    { id: 'cameras',    icon: ICONS.shieldCheck, emoji: '📹', label: 'wizard_s_cameras' },
    { id: 'network',    icon: ICONS.wifi,        emoji: '📡', label: 'wizard_s_network' }
  ];

  const SMART_HOME_OPTS = [
    { id: 'lighting', icon: ICONS.lightbulb,   emoji: '💡', label: 'wizard_sh_lighting' },
    { id: 'climate',  icon: ICONS.thermometer, emoji: '🌡️', label: 'wizard_sh_climate' },
    { id: 'curtains', icon: ICONS.blinds,      emoji: '🪟', label: 'wizard_sh_curtains' },
    { id: 'audio',    icon: ICONS.volume,      emoji: '🔊', label: 'wizard_sh_audio' },
    { id: 'scenes',   icon: ICONS.film,        emoji: '🎬', label: 'wizard_sh_scenes' },
    { id: 'voice',    icon: ICONS.mic,         emoji: '🗣️', label: 'wizard_sh_voice' }
  ];

  const ELECTRICAL_OPTS = [
    { id: 'new_install',        icon: ICONS.plug,     emoji: '🔌', label: 'wizard_e_new_install' },
    { id: 'full_renovation',    icon: ICONS.hammer,   emoji: '🛠️', label: 'wizard_e_full_renov' },
    { id: 'partial_renovation', icon: ICONS.wrench,   emoji: '🔧', label: 'wizard_e_partial_renov' },
    { id: 'repair',             icon: ICONS.lifeBuoy, emoji: '🛟', label: 'wizard_e_repair' },
    { id: 'panel',              icon: ICONS.panel,    emoji: '⚡', label: 'wizard_e_panel' }
  ];

  const CAMERA_OPTS = [
    { id: 'indoor',   icon: ICONS.camera, emoji: '📹', label: 'wizard_c_indoor' },
    { id: 'outdoor',  icon: ICONS.cctv,   emoji: '🏠', label: 'wizard_c_outdoor' },
    { id: 'doorbell', icon: ICONS.bell,   emoji: '🔔', label: 'wizard_c_doorbell' },
    { id: 'lock',     icon: ICONS.lock,   emoji: '🔒', label: 'wizard_c_lock' },
    { id: 'alarm',    icon: ICONS.siren,  emoji: '🚨', label: 'wizard_c_alarm' }
  ];
  // Only these picks count as "real" cameras that need a quantity. Smart
  // doorbell, smart lock and alarm system are single-unit installations.
  const ACTUAL_CAMERA_IDS = ['indoor', 'outdoor'];
  function hasActualCamera() {
    for (let i = 0; i < state.cameras.length; i++) {
      if (ACTUAL_CAMERA_IDS.indexOf(state.cameras[i]) !== -1) return true;
    }
    return false;
  }

  const CAMERA_COUNTS = [
    { id: '1-2', icon: ICONS.dotGreen,  emoji: '🟢', label: 'wizard_cc_few' },
    { id: '3-5', icon: ICONS.dotYellow, emoji: '🟡', label: 'wizard_cc_medium' },
    { id: '6+',  icon: ICONS.dotRed,    emoji: '🔴', label: 'wizard_cc_many' }
  ];

  const NETWORK_OPTS = [
    { id: 'weak_signal', icon: ICONS.signalLow,  emoji: '📶', label: 'wizard_n_weak' },
    { id: 'dead_zones',  icon: ICONS.wifiOff,    emoji: '📵', label: 'wizard_n_dead_zones' },
    { id: 'slow',        icon: ICONS.turtle,     emoji: '🐌', label: 'wizard_n_slow' },
    { id: 'new_setup',   icon: ICONS.plusCircle, emoji: '🆕', label: 'wizard_n_new_setup' },
    { id: 'other',       icon: ICONS.helpCircle, emoji: '❓', label: 'wizard_n_other' }
  ];

  const PROJECT_STAGES = [
    { id: 'building',   icon: ICONS.hardHat,     emoji: '🏗️', label: 'wizard_st_building' },
    { id: 'renovating', icon: ICONS.paintRoller, emoji: '🔨', label: 'wizard_st_renovating' },
    { id: 'completed',  icon: ICONS.checkCircle, emoji: '✅', label: 'wizard_st_completed' },
    { id: 'planning',   icon: ICONS.calendar,    emoji: '📅', label: 'wizard_st_planning' }
  ];

  const BUDGET_OPTS = [
    { id: 'under_5k',  label: 'wizard_bg_under_5k' },
    { id: '5_15k',     label: 'wizard_bg_5_15k' },
    { id: '15_50k',    label: 'wizard_bg_15_50k' },
    { id: '50_100k',   label: 'wizard_bg_50_100k' },
    { id: '100_250k',  label: 'wizard_bg_100_250k' },
    { id: 'over_250k', label: 'wizard_bg_over_250k' },
    { id: 'discuss',   label: 'wizard_bg_discuss' }
  ];

  // ---------- Logic helpers ----------
  function shouldShowBudget() {
    if (state.electrical === 'new_install' || state.electrical === 'full_renovation') return true;
    if (state.services.includes('smart_home') && state.smartHome.length > 0) return true;
    if (state.network.includes('new_setup')) return true;
    return false;
  }

  function buildStepSequence() {
    const steps = ['building', 'services'];
    if (state.services.includes('smart_home')) steps.push('smart_home');
    if (state.services.includes('electrical')) steps.push('electrical');
    if (state.services.includes('cameras')) steps.push('cameras');
    if (state.services.includes('network')) steps.push('network');
    steps.push('details', 'summary');
    return steps;
  }

  function getOptionById(list, id) {
    for (let i = 0; i < list.length; i++) if (list[i].id === id) return list[i];
    return null;
  }
  function labelsFor(list, ids) {
    return ids.map(function (id) {
      const o = getOptionById(list, id);
      return o ? t(o.label, o.id) : id;
    });
  }

  // ---------- DOM helpers ----------

  // ---------- Renderers ----------
  function renderOptionGrid(list, opts) {
    opts = opts || {};
    const multi = !!opts.multi;
    const isSelected = opts.isSelected || function () { return false; };
    const onPick = opts.onPick || function () {};
    // Every answer that has an icon shows it (owner's choice, 2026-11-19); lists without icons
    // (the budget) are compact text cards.
    const withIcons = list.some(function (item) { return !!item.icon; });
    const wrap = el('div', {
      class: withIcons ? 'fs-options' : 'fs-options fs-compact'
    });
    list.forEach(function (item) {
      const sel = !!isSelected(item.id);
      const btn = el('button', {
        type: 'button',
        class: 'fs-option' + (sel ? ' fs-selected' : ''),
        'data-id': item.id,
        'aria-pressed': sel ? 'true' : 'false',
        on: {
          click: function () { onPick(item.id); }
        }
      }, [
        withIcons && item.icon ? el('span', { class: 'fs-option-icon', 'aria-hidden': 'true', html: item.icon }) : null,
        el('span', { class: 'fs-option-label' }, t(item.label, item.id))
      ]);
      wrap.appendChild(btn);
    });
    multi; // (kept for clarity; selection logic in onPick)
    return wrap;
  }

  function setError(body, message) {
    const old = body.querySelector('.fs-error');
    if (old) old.remove();
    if (!message) return;
    const e = el('div', { class: 'fs-error fs-error-visible' }, message);
    body.appendChild(e);
  }

  // In-place update of option buttons' selected state — avoids re-rendering
  // the whole step (and replaying its fsFadeIn animation) on every click.
  function updateOptionStates(grid, isSelected) {
    if (!grid) return;
    const btns = grid.querySelectorAll('.fs-option');
    for (let i = 0; i < btns.length; i++) {
      const btn = btns[i];
      const id = btn.getAttribute('data-id');
      const sel = !!isSelected(id);
      btn.classList.toggle('fs-selected', sel);
      btn.setAttribute('aria-pressed', sel ? 'true' : 'false');
    }
  }

  function renderStep(stepKey, body) {
    body.innerHTML = '';
    const wrap = el('div', { class: 'fs-step-fade' });
    body.appendChild(wrap);
    // the wizard's name sits above the first question only (design D: the head shows the step)
    if (currentIndex === 0) wrap.appendChild(el('p', { class: 'fs-kicker' }, t('wizard_title', 'Find Your Perfect Solution')));

    if (stepKey === 'building') {
      wrap.appendChild(el('h3', { class: 'fs-question' }, t('wizard_q_building', 'What type of building is this for?')));
      const grid = renderOptionGrid(BUILDING_TYPES, {
        isSelected: function (id) { return state.buildingType === id; },
        onPick: function (id) {
          state.buildingType = id;
          updateOptionStates(grid, function (x) { return state.buildingType === x; });
          updateFooter();
        }
      });
      wrap.appendChild(grid);
      return;
    }

    if (stepKey === 'services') {
      wrap.appendChild(el('h3', { class: 'fs-question' }, t('wizard_q_services', 'Which services do you need?')));
      wrap.appendChild(el('p', { class: 'fs-question-hint' }, t('wizard_q_services_hint', 'Select all that apply')));
      const grid = renderOptionGrid(SERVICES, {
        multi: true,
        isSelected: function (id) { return state.services.includes(id); },
        onPick: function (id) {
          const i = state.services.indexOf(id);
          if (i >= 0) state.services.splice(i, 1);
          else state.services.push(id);
          updateOptionStates(grid, function (x) { return state.services.includes(x); });
          updateFooter();
        }
      });
      wrap.appendChild(grid);
      return;
    }

    if (stepKey === 'smart_home') {
      wrap.appendChild(el('h3', { class: 'fs-question' }, t('wizard_q_smart_home', 'What would you like to control?')));
      wrap.appendChild(el('p', { class: 'fs-question-hint' }, t('wizard_q_services_hint', 'Select all that apply')));
      const grid = renderOptionGrid(SMART_HOME_OPTS, {
        multi: true,
        isSelected: function (id) { return state.smartHome.includes(id); },
        onPick: function (id) {
          const i = state.smartHome.indexOf(id);
          if (i >= 0) state.smartHome.splice(i, 1);
          else state.smartHome.push(id);
          updateOptionStates(grid, function (x) { return state.smartHome.includes(x); });
          updateFooter();
        }
      });
      wrap.appendChild(grid);
      return;
    }

    if (stepKey === 'electrical') {
      wrap.appendChild(el('h3', { class: 'fs-question' }, t('wizard_q_electrical', 'What type of electrical work?')));
      const grid = renderOptionGrid(ELECTRICAL_OPTS, {
        layout: 'list',
        isSelected: function (id) { return state.electrical === id; },
        onPick: function (id) {
          state.electrical = id;
          updateOptionStates(grid, function (x) { return state.electrical === x; });
          updateFooter();
        }
      });
      wrap.appendChild(grid);
      return;
    }

    if (stepKey === 'cameras') {
      // Section 1 — equipment
      const s1 = el('div', { class: 'fs-section' });
      s1.appendChild(el('h3', { class: 'fs-question' }, t('wizard_q_cameras', 'What do you need?')));
      s1.appendChild(el('p', { class: 'fs-question-hint' }, t('wizard_q_services_hint', 'Select all that apply')));

      // The count section is conditionally inserted/removed in-place when
      // the user picks/unpicks the first camera type — never re-rendering
      // the equipment grid above (which would replay the fade animation).
      let countSection = null;
      function buildCountSection() {
        const s2 = el('div', { class: 'fs-section' });
        s2.appendChild(el('h3', { class: 'fs-question' }, t('wizard_q_camera_count', 'Approximate number of cameras')));
        const countGrid = renderOptionGrid(CAMERA_COUNTS, {
          isSelected: function (id) { return state.cameraCount === id; },
          onPick: function (id) {
            state.cameraCount = id;
            updateOptionStates(countGrid, function (x) { return state.cameraCount === x; });
            updateFooter();
          }
        });
        s2.appendChild(countGrid);
        return s2;
      }
      function syncCountSection() {
        const need = hasActualCamera();
        if (need && !countSection) {
          countSection = buildCountSection();
          wrap.appendChild(countSection);
        } else if (!need && countSection) {
          countSection.remove();
          countSection = null;
          // Reset count so a stale value isn't sent if user later adds a camera
          state.cameraCount = null;
        }
      }

      const camGrid = renderOptionGrid(CAMERA_OPTS, {
        multi: true,
        isSelected: function (id) { return state.cameras.includes(id); },
        onPick: function (id) {
          const i = state.cameras.indexOf(id);
          if (i >= 0) state.cameras.splice(i, 1);
          else state.cameras.push(id);
          updateOptionStates(camGrid, function (x) { return state.cameras.includes(x); });
          syncCountSection();
          updateFooter();
        }
      });
      s1.appendChild(camGrid);
      wrap.appendChild(s1);

      // Initial mount: show count section if returning to step with selections
      syncCountSection();
      return;
    }

    if (stepKey === 'network') {
      wrap.appendChild(el('h3', { class: 'fs-question' }, t('wizard_q_network', "What's the issue?")));
      wrap.appendChild(el('p', { class: 'fs-question-hint' }, t('wizard_q_services_hint', 'Select all that apply')));

      // The "Other" free-text block is inserted/removed in-place whenever
      // the user picks/unpicks the "other" chip — without re-rendering the
      // chips grid above.
      let otherBlock = null;
      function buildOtherBlock() {
        const block = el('div', { class: 'fs-section' });
        block.appendChild(el('label', {
          class: 'fs-input-label',
          for: 'fs-network-other'
        }, [
          t('wizard_n_other_label', 'Tell us briefly...'),
          el('span', { class: 'fs-input-optional' }, t('wizard_optional', '(optional)'))
        ]));
        block.appendChild(el('input', {
          id: 'fs-network-other',
          type: 'text',
          class: 'fs-input',
          value: state.networkOther,
          on: { input: function (e) { state.networkOther = e.target.value; } }
        }));
        return block;
      }
      function syncOtherBlock() {
        const want = state.network.includes('other');
        if (want && !otherBlock) {
          otherBlock = buildOtherBlock();
          wrap.appendChild(otherBlock);
        } else if (!want && otherBlock) {
          otherBlock.remove();
          otherBlock = null;
        }
      }

      const grid = renderOptionGrid(NETWORK_OPTS, {
        multi: true,
        isSelected: function (id) { return state.network.includes(id); },
        onPick: function (id) {
          const i = state.network.indexOf(id);
          if (i >= 0) state.network.splice(i, 1);
          else state.network.push(id);
          updateOptionStates(grid, function (x) { return state.network.includes(x); });
          syncOtherBlock();
          updateFooter();
        }
      });
      wrap.appendChild(grid);

      syncOtherBlock();
      return;
    }

    if (stepKey === 'details') {
      // Stage (required)
      const s1 = el('div', { class: 'fs-section' });
      s1.appendChild(el('h3', { class: 'fs-question' }, t('wizard_q_stage', 'Project stage')));
      const stageGrid = renderOptionGrid(PROJECT_STAGES, {
        isSelected: function (id) { return state.projectStage === id; },
        onPick: function (id) {
          state.projectStage = id;
          updateOptionStates(stageGrid, function (x) { return state.projectStage === x; });
          updateFooter();
        }
      });
      s1.appendChild(stageGrid);
      wrap.appendChild(s1);

      // City (optional)
      const s2 = el('div', { class: 'fs-section' });
      s2.appendChild(el('label', {
        class: 'fs-input-label', for: 'fs-city'
      }, [
        t('wizard_q_city', 'City'),
        el('span', { class: 'fs-input-optional' }, t('wizard_optional', '(optional)'))
      ]));
      s2.appendChild(el('input', {
        id: 'fs-city', type: 'text', class: 'fs-input',
        placeholder: t('wizard_q_city_ph', 'e.g. Dubai, Abu Dhabi, Sharjah...'),
        value: state.city,
        on: { input: function (e) { state.city = e.target.value; } }
      }));
      wrap.appendChild(s2);

      // Name (optional)
      const s3 = el('div', { class: 'fs-section' });
      s3.appendChild(el('label', {
        class: 'fs-input-label', for: 'fs-name'
      }, [
        t('wizard_q_name', 'Your name'),
        el('span', { class: 'fs-input-optional' }, t('wizard_optional', '(optional)'))
      ]));
      s3.appendChild(el('input', {
        id: 'fs-name', type: 'text', class: 'fs-input',
        placeholder: t('wizard_q_name_ph', 'How should we address you?'),
        value: state.name,
        on: { input: function (e) { state.name = e.target.value; } }
      }));
      wrap.appendChild(s3);

      // Budget (conditional, optional)
      if (shouldShowBudget()) {
        const s4 = el('div', { class: 'fs-section' });
        s4.appendChild(el('h3', { class: 'fs-question' }, [
          t('wizard_q_budget', 'Approximate budget'),
          el('span', { class: 'fs-input-optional' }, ' ' + t('wizard_optional', '(optional)'))
        ]));
        const budgetGrid = renderOptionGrid(BUDGET_OPTS, {
          layout: 'list',
          isSelected: function (id) { return state.budget === id; },
          onPick: function (id) {
            state.budget = (state.budget === id) ? null : id;
            updateOptionStates(budgetGrid, function (x) { return state.budget === x; });
            updateFooter();
          }
        });
        s4.appendChild(budgetGrid);
        wrap.appendChild(s4);
      }
      return;
    }

    if (stepKey === 'summary') {
      wrap.appendChild(el('h3', { class: 'fs-question' }, t('wizard_summary_title', 'Your Selection')));
      wrap.appendChild(el('p', { class: 'fs-question-hint' }, t('wizard_summary_lead', 'Review your choices, then send your inquiry to our team.')));
      wrap.appendChild(renderSummary());
      // the "send on WhatsApp" key itself sits in the footer, where "next" was (updateFooter)
      wrap.appendChild(el('p', { class: 'fs-question-hint fs-summary-cta-lead' }, t('wizard_summary_cta_lead', 'Tap below to share your project details with us on WhatsApp.')));
      if (SE.planner && SE.contact) {
        wrap.appendChild(el('button', {
          type: 'button', class: 'fs-btn fs-btn-secondary fs-copy',
          on: { click: function () { SE.share(buildText(), this.querySelector('.fs-send-label')); } },
          html: COPY_SVG + '<span class="fs-send-label">' + SE.escapeHtml(t('wizard_send_whatsapp', 'Copy or share')) + '</span>'
        }));
      }
      return;
    }
  }

  // One table, as in the prototype: label | answer per row. (The emoji stay in the WhatsApp message.)
  function renderSummary() {
    const list = el('dl', { class: 'fs-summary' });

    function addRow(icon, label, value) {
      if (!value) return;
      list.appendChild(el('div', null, [el('dt', null, label), el('dd', null, value)]));
    }

    if (state.buildingType) {
      const bt = getOptionById(BUILDING_TYPES, state.buildingType);
      addRow(bt ? bt.emoji : '🏠', t('wizard_summary_building', 'Building Type'), bt ? t(bt.label, bt.id) : state.buildingType);
    }
    if (state.services.length) {
      addRow('🛠️', t('wizard_summary_services', 'Services'), labelsFor(SERVICES, state.services).join(' • '));
    }
    if (state.smartHome.length) {
      addRow('🏠', t('wizard_summary_smart_home', 'Smart Home Controls'), labelsFor(SMART_HOME_OPTS, state.smartHome).join(' • '));
    }
    if (state.electrical) {
      const e = getOptionById(ELECTRICAL_OPTS, state.electrical);
      addRow('⚡', t('wizard_summary_electrical', 'Electrical Work'), e ? t(e.label, e.id) : state.electrical);
    }
    if (state.cameras.length) {
      addRow('📹', t('wizard_summary_cameras', 'Security Setup'), labelsFor(CAMERA_OPTS, state.cameras).join(' • '));
    }
    if (state.cameraCount && hasActualCamera()) {
      const cc = getOptionById(CAMERA_COUNTS, state.cameraCount);
      addRow('🔢', t('wizard_summary_camera_count', 'Number of Cameras'), cc ? t(cc.label, cc.id) : state.cameraCount);
    }
    if (state.network.length) {
      const labels = labelsFor(NETWORK_OPTS, state.network);
      let value = labels.join(' • ');
      if (state.network.includes('other') && state.networkOther.trim()) {
        value += ' — "' + state.networkOther.trim() + '"';
      }
      addRow('📡', t('wizard_summary_network', 'Network Issue'), value);
    }
    if (state.projectStage) {
      const s = getOptionById(PROJECT_STAGES, state.projectStage);
      addRow(s ? s.emoji : '🏗️', t('wizard_summary_stage', 'Project Stage'), s ? t(s.label, s.id) : state.projectStage);
    }
    if (state.city.trim()) {
      addRow('📍', t('wizard_summary_city', 'City'), state.city.trim());
    }
    if (state.name.trim()) {
      addRow('👤', t('wizard_summary_name', 'Name'), state.name.trim());
    }
    if (state.budget) {
      const b = getOptionById(BUDGET_OPTS, state.budget);
      addRow('💰', t('wizard_summary_budget', 'Budget'), b ? t(b.label, b.id) : state.budget);
    }
    return list;
  }

  // ---------- WhatsApp message ----------
  function buildWhatsAppHref() { return SE.whatsapp(buildText()); }
  function buildText() {
    const lines = [];
    const greeting = state.name.trim()
      ? t('wizard_msg_greet_named', "Hello! My name is {name}.").replace('{name}', state.name.trim())
      : t('wizard_msg_greet', 'Hello!');
    lines.push(greeting);
    lines.push(t('wizard_msg_intro', 'I am interested in a project with the following details:'));
    lines.push('');

    function pushRow(icon, label, value) {
      if (!value) return;
      lines.push(icon + ' ' + label + ': ' + value);
    }

    if (state.buildingType) {
      const bt = getOptionById(BUILDING_TYPES, state.buildingType);
      pushRow(bt ? bt.emoji : '🏠', t('wizard_summary_building', 'Building'), bt ? t(bt.label, bt.id) : state.buildingType);
    }
    if (state.services.length) {
      pushRow('🛠️', t('wizard_summary_services', 'Services'), labelsFor(SERVICES, state.services).join(', '));
    }
    if (state.smartHome.length) {
      pushRow('🏠', t('wizard_summary_smart_home', 'Smart Home'), labelsFor(SMART_HOME_OPTS, state.smartHome).join(', '));
    }
    if (state.electrical) {
      const e = getOptionById(ELECTRICAL_OPTS, state.electrical);
      pushRow('⚡', t('wizard_summary_electrical', 'Electrical'), e ? t(e.label, e.id) : state.electrical);
    }
    if (state.cameras.length) {
      let v = labelsFor(CAMERA_OPTS, state.cameras).join(', ');
      if (state.cameraCount && hasActualCamera()) {
        const cc = getOptionById(CAMERA_COUNTS, state.cameraCount);
        v += ' (' + (cc ? t(cc.label, cc.id) : state.cameraCount) + ')';
      }
      pushRow('📹', t('wizard_summary_cameras', 'Security'), v);
    }
    if (state.network.length) {
      let v = labelsFor(NETWORK_OPTS, state.network).join(', ');
      if (state.network.includes('other') && state.networkOther.trim()) {
        v += ' — "' + state.networkOther.trim() + '"';
      }
      pushRow('📡', t('wizard_summary_network', 'Network'), v);
    }
    if (state.projectStage) {
      const s = getOptionById(PROJECT_STAGES, state.projectStage);
      pushRow(s ? s.emoji : '🏗️', t('wizard_summary_stage', 'Stage'), s ? t(s.label, s.id) : state.projectStage);
    }
    if (state.city.trim()) {
      pushRow('📍', t('wizard_summary_city', 'City'), state.city.trim());
    }
    if (state.budget) {
      const b = getOptionById(BUDGET_OPTS, state.budget);
      pushRow('💰', t('wizard_summary_budget', 'Budget'), b ? t(b.label, b.id) : state.budget);
    }

    lines.push('');
    lines.push(t('wizard_msg_outro', 'Please contact me to discuss the details. Thank you!'));

    return lines.join('\n');
  }

  // ---------- Validation per step ----------
  function isCurrentStepValid() {
    const key = stepSequence[currentIndex];
    switch (key) {
      case 'building':   return !!state.buildingType;
      case 'services':   return state.services.length > 0;
      case 'smart_home': return state.smartHome.length > 0;
      case 'electrical': return !!state.electrical;
      case 'cameras':    return state.cameras.length > 0 && (!hasActualCamera() || !!state.cameraCount);
      case 'network':    return state.network.length > 0;
      case 'details':    return !!state.projectStage;
      case 'summary':    return true;
      default:           return true;
    }
  }

  // ---------- Footer / progress / nav ----------
  function updateProgress() {
    const total = stepSequence.length;
    const cur = currentIndex + 1;
    const pct = Math.round((cur / total) * 100);
    const bar = modalEl.querySelector('.fs-progress-bar');
    const text = modalEl.querySelector('.fs-progress-text');
    if (bar) bar.style.width = pct + '%';
    if (text) text.textContent = t('wizard_step', 'Step {n} of {total}')
      .replace('{n}', String(cur))
      .replace('{total}', String(total));
  }

  function updateFooter() {
    const back = modalEl.querySelector('.fs-back');
    const next = modalEl.querySelector('.fs-next');
    const isFirst = currentIndex === 0;
    const isSummary = stepSequence[currentIndex] === 'summary';
    const isLastQuestion = currentIndex === stepSequence.length - 2; // last before summary
    const send = modalEl.querySelector('.fs-send');
    back.style.visibility = isFirst ? 'hidden' : 'visible';
    if (isSummary) {
      // On summary the WhatsApp key replaces "next", in the same place (as in the prototype)
      next.style.display = 'none';
      send.hidden = false;
      send.href = COPY_ONLY ? '#' : buildWhatsAppHref();
    } else {
      send.hidden = true;
      next.style.display = '';
      next.innerHTML = '';
      next.appendChild(document.createTextNode(isLastQuestion
        ? t('wizard_finish', 'Show Recommendation')
        : t('wizard_next', 'Next')));
      next.insertAdjacentHTML('beforeend', ARROW);
      const valid = isCurrentStepValid();
      next.setAttribute('aria-disabled', valid ? 'false' : 'true');
      if (valid) next.removeAttribute('disabled'); else next.setAttribute('disabled', 'disabled');
    }
    updateProgress();
  }

  function goNext() {
    if (!isCurrentStepValid()) {
      const body = modalEl.querySelector('.fs-body');
      setError(body, t('wizard_required_msg', 'Please make a selection to continue'));
      return;
    }
    // Recompute sequence in case services changed in step 2
    const newSeq = buildStepSequence();
    // Find next step: keep steps consistent with current state
    if (currentIndex < newSeq.length - 1) {
      stepSequence = newSeq;
      currentIndex = currentIndex + 1;
      // Safety: ensure new currentIndex still corresponds to a relevant step
      if (currentIndex >= stepSequence.length) currentIndex = stepSequence.length - 1;
      renderStep(stepSequence[currentIndex], modalEl.querySelector('.fs-body'));
      updateFooter();
    }
  }

  function goBack() {
    if (currentIndex > 0) {
      currentIndex -= 1;
      stepSequence = buildStepSequence();
      if (currentIndex >= stepSequence.length) currentIndex = stepSequence.length - 1;
      renderStep(stepSequence[currentIndex], modalEl.querySelector('.fs-body'));
      updateFooter();
    }
  }

  // ---------- Mount / open / close ----------
  function buildModal() {
    modal = SE.modal({
      name: 'fs',
      id: 'fs-modal-root',
      labelledBy: 'fs-title',
      closeLabel: t('wizard_close', 'Close'),
      onClose: close
    });
    // Progress bar/text are populated by updateFooter() — which always runs
    // synchronously after buildModal() and before the modal becomes visible.
    // Head as in the prototype: the step ("Step 2 of 5") beside the close key, the wire under it.
    // The wizard's name stays for screen readers (and shows above the first question).
    const header = el('header', { class: 'fs-header' }, [
      el('h2', { id: 'fs-title', class: 'fs-sr' }, t('wizard_title', 'Find Your Perfect Solution')),
      el('div', { class: 'fs-top' }, el('span', { class: 'fs-progress-text' }, '')),
      el('div', { class: 'fs-progress' }, [
        el('div', { class: 'fs-progress-track' }, el('div', { class: 'fs-progress-bar' }))
      ])
    ]);
    modal.panel.appendChild(header);
    modal.panel.appendChild(el('div', { class: 'fs-body' }));
    modal.panel.appendChild(el('footer', { class: 'fs-footer' }, [
      el('button', {
        type: 'button', class: 'fs-btn fs-btn-secondary fs-back',
        on: { click: goBack }
      }, t('wizard_back', 'Back')),
      el('button', {
        type: 'button', class: 'fs-btn fs-btn-primary fs-next',
        on: { click: goNext }
      }, t('wizard_next', 'Next')),
      el('a', {
        class: 'fs-btn fs-btn-primary fs-send', hidden: true,
        href: '#', target: '_blank', rel: 'noopener noreferrer',
        on: { click: function (e) {
          if (!COPY_ONLY) return;
          e.preventDefault();
          SE.share(buildText(), this.querySelector('.fs-send-label'));
        } },
        html: (COPY_ONLY ? COPY_SVG : WA_SVG) + '<span class="fs-send-label">' + SE.escapeHtml(SE.planner && !COPY_ONLY
          ? t('spa_cta_whatsapp', 'Free advice on WhatsApp') : t('wizard_send_whatsapp', 'Send via WhatsApp')) + '</span>'
      })
    ]));
    return modal.root;
  }

  // opts.building (optional): a BUILDING_TYPES id chosen before opening (the homepage's
  // "who we work with" cards); the wizard then starts on the next question.
  async function open(opts) {
    dict = await SE.locale();

    state = freshState();
    stepSequence = buildStepSequence();
    currentIndex = 0;
    const preset = opts && opts.building && getOptionById(BUILDING_TYPES, opts.building);
    if (preset) {
      state.buildingType = preset.id;
      stepSequence = buildStepSequence();
      currentIndex = Math.min(1, stepSequence.length - 1);
    }
    modalEl = buildModal();     // also removes any wizard still fading out
    renderStep(stepSequence[currentIndex], modalEl.querySelector('.fs-body'));
    updateFooter();
    modal.show();
    // Focus first focusable element after opening
    setTimeout(function () {
      const first = modalEl && modalEl.querySelector('.fs-option, .fs-input');
      if (first) first.focus({ preventScroll: true });
    }, 250);
  }

  function close() {
    if (!modal) return;
    modal.hide();
    modal = null;
    modalEl = null;
  }

  // ---------- Trigger handling ----------
  // Click delegation lives in the inline bootstrap script in each HTML
  // template — that script registers during HTML parsing (before this defer
  // script executes), so a quick click on the "Book a Free Consultation"
  // button right after page load is captured even if find-solution.js has
  // not finished loading yet. The bootstrap retries until window.FindSolution
  // is available, then calls FindSolution.open().

  // Escape closes modal
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && modalEl && modalEl.classList.contains('fs-visible')) close();
  });

  // Public API
  window.FindSolution = { open: open, close: close };
})();
