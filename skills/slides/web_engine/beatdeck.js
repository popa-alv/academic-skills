/* ==========================================================================
   Beatdeck Web Engine — Core Runtime
   Zero-build, 100% offline, deterministic { scene, beat } routing & sync
   ========================================================================== */

(function () {
  'use strict';

  var VALID_THEMES = [
    'editorial_ink',
    'swiss_cobalt',
    'botanical_ivory',
    'terracotta_stone',
    'academic_navy',
    'midnight_amber'
  ];

  var SYNC_CHANNEL_NAME = 'beatdeck-sync';
  var STORAGE_STATE_KEY = 'beatdeck-sync-state';
  var STORAGE_CMD_KEY = 'beatdeck-sync-cmd';
  var CLIENT_ID = 'deck-' + Math.random().toString(36).slice(2, 10);

  var stageEl = null;
  var viewportEl = null;
  var progressFillEl = null;
  var counterEl = null;
  var overviewEl = null;
  var overviewGridEl = null;
  var blackoutEl = null;
  var debugHudEl = null;

  var scenes = []; // { index, el, title, kicker, notes, maxBeat }
  var currentScene = 1;
  var currentBeat = 1;
  var currentScale = 1;
  var isOverviewOpen = false;
  var isBlackoutOpen = false;
  var isDebugOpen = false;
  var suppressNextHashChange = false;
  var lastCmdTs = 0;

  var bc = null;
  var countupRafMap = new WeakMap();

  function prefersReducedMotion() {
    return typeof window.matchMedia === 'function' &&
      window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  }

  function clamp(num, min, max) {
    return Math.max(min, Math.min(max, num));
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function getQueryParam(name) {
    try {
      var params = new URLSearchParams(window.location.search);
      return params.get(name);
    } catch (_) {
      return null;
    }
  }

  /* ---------- Theme & Viewport Scaling ---------- */

  function applyTheme(themeName) {
    var candidate = String(themeName || '').trim();
    if (VALID_THEMES.indexOf(candidate) !== -1) {
      document.documentElement.setAttribute('data-theme', candidate);
    } else if (!document.documentElement.getAttribute('data-theme')) {
      document.documentElement.setAttribute('data-theme', 'editorial_ink');
    }
    return document.documentElement.getAttribute('data-theme') || 'editorial_ink';
  }

  function updateStageScale() {
    var vw = window.innerWidth || document.documentElement.clientWidth || 1920;
    var vh = window.innerHeight || document.documentElement.clientHeight || 1080;
    currentScale = Math.min(vw / 1920, vh / 1080);
    document.documentElement.style.setProperty('--bd-scale', currentScale.toFixed(6));
    if (isDebugOpen) {
      renderDebugHud();
    }
  }

  /* ---------- Scene Mounting & Metadata ---------- */

  function computeEdgeLength(el) {
    if (!el) return 300;
    try {
      if (typeof el.getTotalLength === 'function') {
        var len = el.getTotalLength();
        if (Number.isFinite(len) && len > 0) return len;
      }
    } catch (_) {
      // Fallback for SVG elements not yet measurable
    }
    var tag = (el.tagName || '').toLowerCase();
    if (tag === 'line') {
      var x1 = parseFloat(el.getAttribute('x1') || '0');
      var y1 = parseFloat(el.getAttribute('y1') || '0');
      var x2 = parseFloat(el.getAttribute('x2') || '0');
      var y2 = parseFloat(el.getAttribute('y2') || '0');
      var dist = Math.hypot(x2 - x1, y2 - y1);
      return dist > 0 ? dist : 300;
    }
    return 300;
  }

  function computeSceneMaxBeat(sceneEl, dataScene) {
    var maxBeat = 1;
    var declared = Number(
      sceneEl.getAttribute('data-beats') ||
      (dataScene && dataScene.beats) ||
      0
    );
    if (Number.isFinite(declared) && declared > maxBeat) {
      maxBeat = Math.floor(declared);
    }

    var beatAttrs = [
      'data-beat',
      'data-beat-from',
      'data-beat-until',
      'data-beat-only',
      'data-draw-beat',
      'data-crash-beat'
    ];

    var allEls = sceneEl.querySelectorAll(
      '[data-beat], [data-beat-from], [data-beat-until], [data-beat-only], [data-dim-after], [data-draw-beat], [data-crash-beat]'
    );

    for (var i = 0; i < allEls.length; i++) {
      var el = allEls[i];
      for (var j = 0; j < beatAttrs.length; j++) {
        var val = el.getAttribute(beatAttrs[j]);
        if (val !== null) {
          var n = parseInt(val, 10);
          if (Number.isFinite(n) && n > maxBeat) {
            maxBeat = n;
          }
        }
      }
      var dimVal = el.getAttribute('data-dim-after');
      if (dimVal !== null) {
        var dn = parseInt(dimVal, 10);
        if (Number.isFinite(dn) && dn + 1 > maxBeat) {
          maxBeat = dn + 1;
        }
      }
    }

    return Math.max(1, maxBeat);
  }

  function buildScenesFromData(data) {
    if (!stageEl || !data || !Array.isArray(data.scenes)) return;
    if (stageEl.querySelectorAll('.bd-scene').length > 0) return;

    data.scenes.forEach(function (item, idx) {
      var section = document.createElement('section');
      section.className = 'bd-scene' + (item.cover ? ' is-cover' : '');
      section.setAttribute('data-scene', String(item.id || idx + 1));
      if (item.title) section.setAttribute('data-title', item.title);
      if (item.kicker) section.setAttribute('data-kicker', item.kicker);
      if (item.beats) section.setAttribute('data-beats', String(item.beats));
      if (item.notes) section.setAttribute('data-notes', item.notes);

      if (typeof item.html === 'string') {
        section.innerHTML = item.html;
      } else {
        var headerHtml = '<div class="bd-header">';
        if (item.kicker) {
          headerHtml += '<div class="bd-kicker">' + escapeHtml(item.kicker) + '</div>';
        }
        if (item.title) {
          headerHtml += '<h1 class="bd-action-title">' + escapeHtml(item.title) + '</h1>';
        }
        if (item.subtitle) {
          headerHtml += '<p class="bd-subtitle">' + escapeHtml(item.subtitle) + '</p>';
        }
        headerHtml += '</div>';
        var bodyHtml = typeof item.body === 'string'
          ? '<div class="bd-body">' + item.body + '</div>'
          : '';
        section.innerHTML = headerHtml + bodyHtml;
      }

      stageEl.appendChild(section);
    });
  }

  function initScenes() {
    var data = window.BEATDECK_DATA || {};
    var queryTheme = getQueryParam('theme');
    var theme = applyTheme(queryTheme || data.theme || document.documentElement.getAttribute('data-theme'));

    if (data.title && (!document.title || document.title === 'Beatdeck Presentation')) {
      document.title = data.title;
    }

    buildScenesFromData(data);

    var sceneNodes = Array.prototype.slice.call(stageEl.querySelectorAll('.bd-scene'));
    scenes = sceneNodes.map(function (el, idx) {
      var dataScene = (Array.isArray(data.scenes) && data.scenes[idx]) ? data.scenes[idx] : {};
      var num = idx + 1;
      el.setAttribute('data-scene', String(num));

      var titleEl = el.querySelector('.bd-action-title');
      var kickerEl = el.querySelector('.bd-kicker');
      var notesEl = el.querySelector('.bd-notes');

      var title = el.getAttribute('data-title') ||
        dataScene.title ||
        (titleEl ? titleEl.textContent.trim() : '') ||
        ('Scene ' + num);
      var kicker = el.getAttribute('data-kicker') ||
        dataScene.kicker ||
        (kickerEl ? kickerEl.textContent.trim() : '') ||
        '';
      var notes = el.getAttribute('data-notes') ||
        (notesEl ? notesEl.textContent.trim() : '') ||
        dataScene.notes ||
        '';

      // Initialize SVG edges
      var edges = el.querySelectorAll('.bd-edge[data-draw-beat]');
      for (var i = 0; i < edges.length; i++) {
        var edge = edges[i];
        var len = computeEdgeLength(edge);
        edge.dataset.edgeLength = String(len);
        edge.style.strokeDasharray = String(len);
        edge.style.strokeDashoffset = String(len);
      }

      // Initialize countups with original target text preserved
      var countups = el.querySelectorAll('[data-countup]');
      for (var k = 0; k < countups.length; k++) {
        initCountupElement(countups[k]);
      }

      return {
        index: num,
        el: el,
        title: title,
        kicker: kicker,
        notes: notes,
        maxBeat: computeSceneMaxBeat(el, dataScene)
      };
    });

    ensureStageChrome();
    ensureOverlays();
    return theme;
  }

  function ensureStageChrome() {
    progressFillEl = stageEl.querySelector('.bd-progress-fill');
    if (!progressFillEl) {
      var progress = document.createElement('div');
      progress.className = 'bd-progress';
      progress.setAttribute('aria-hidden', 'true');
      progressFillEl = document.createElement('div');
      progressFillEl.className = 'bd-progress-fill';
      progress.appendChild(progressFillEl);
      stageEl.appendChild(progress);
    }

    counterEl = stageEl.querySelector('.bd-stage-counter');
    if (!counterEl) {
      counterEl = document.createElement('div');
      counterEl.className = 'bd-stage-counter';
      counterEl.setAttribute('aria-hidden', 'true');
      stageEl.appendChild(counterEl);
    }
  }

  /* ---------- Countup Primitive ---------- */

  function parseCountupConfig(el) {
    var rawTarget = String(el.getAttribute('data-countup') || '0').trim();
    var hasCommas = rawTarget.indexOf(',') !== -1 || el.hasAttribute('data-separator');
    var cleaned = rawTarget.replace(/,/g, '');
    var target = parseFloat(cleaned);
    if (!Number.isFinite(target)) target = 0;

    var decimalsAttr = el.getAttribute('data-decimals');
    var decimals = 0;
    if (decimalsAttr !== null && decimalsAttr !== '') {
      var parsedDec = parseInt(decimalsAttr, 10);
      if (Number.isFinite(parsedDec) && parsedDec >= 0) decimals = parsedDec;
    } else if (cleaned.indexOf('.') !== -1) {
      decimals = cleaned.split('.')[1].length;
    }

    var durationAttr = el.getAttribute('data-duration');
    var duration = parseInt(durationAttr || '680', 10);
    if (!Number.isFinite(duration) || duration <= 0) duration = 680;

    return {
      target: target,
      decimals: decimals,
      prefix: el.getAttribute('data-prefix') || '',
      suffix: el.getAttribute('data-suffix') || '',
      separator: el.getAttribute('data-separator') || (hasCommas ? ',' : ''),
      duration: duration
    };
  }

  function formatCountupValue(val, cfg) {
    var fixed = val.toFixed(cfg.decimals);
    if (cfg.separator) {
      var parts = fixed.split('.');
      parts[0] = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, cfg.separator);
      fixed = parts.join('.');
    }
    return cfg.prefix + fixed + cfg.suffix;
  }

  function initCountupElement(el) {
    var cfg = parseCountupConfig(el);
    el._bdCountupCfg = cfg;
    el._bdCountupState = 'idle';
    el.textContent = formatCountupValue(0, cfg);
  }

  function cancelCountup(el) {
    var rafId = countupRafMap.get(el);
    if (rafId) {
      cancelAnimationFrame(rafId);
      countupRafMap.delete(el);
    }
  }

  function updateCountupsForScene(sceneObj, isActive, direction) {
    var els = sceneObj.el.querySelectorAll('[data-countup]');
    for (var i = 0; i < els.length; i++) {
      var el = els[i];
      var cfg = el._bdCountupCfg || parseCountupConfig(el);
      var isHidden = !isActive || el.classList.contains('bd-hidden') || Boolean(el.closest('.bd-hidden'));

      if (isHidden) {
        cancelCountup(el);
        el._bdCountupState = 'idle';
        el.textContent = formatCountupValue(0, cfg);
        continue;
      }

      if (el._bdCountupState === 'done') {
        continue;
      }

      if (direction !== 'forward' || prefersReducedMotion()) {
        cancelCountup(el);
        el.textContent = formatCountupValue(cfg.target, cfg);
        el._bdCountupState = 'done';
      } else {
        animateCountup(el, cfg);
      }
    }
  }

  function animateCountup(el, cfg) {
    cancelCountup(el);
    el._bdCountupState = 'animating';
    var startTime = performance.now();
    var duration = cfg.duration;

    function tick(now) {
      var elapsed = now - startTime;
      var t = Math.min(1, elapsed / duration);
      // Ease out cubic
      var eased = 1 - Math.pow(1 - t, 3);
      var currentVal = cfg.target * eased;
      el.textContent = formatCountupValue(currentVal, cfg);

      if (t < 1) {
        var id = requestAnimationFrame(tick);
        countupRafMap.set(el, id);
      } else {
        el.textContent = formatCountupValue(cfg.target, cfg);
        el._bdCountupState = 'done';
        countupRafMap.delete(el);
      }
    }

    var id = requestAnimationFrame(tick);
    countupRafMap.set(el, id);
  }

  /* ---------- Beat State Application ---------- */

  function applySceneBeats(sceneObj, beat, isActive, direction) {
    var root = sceneObj.el;
    var beatEls = root.querySelectorAll(
      '[data-beat], [data-beat-from], [data-beat-until], [data-beat-only], [data-dim-after]'
    );

    for (var i = 0; i < beatEls.length; i++) {
      var el = beatEls[i];
      var visible = true;

      if (el.hasAttribute('data-beat')) {
        var b = parseInt(el.getAttribute('data-beat'), 10);
        if (Number.isFinite(b) && beat < b) visible = false;
      }
      if (el.hasAttribute('data-beat-from')) {
        var bf = parseInt(el.getAttribute('data-beat-from'), 10);
        if (Number.isFinite(bf) && beat < bf) visible = false;
      }
      if (el.hasAttribute('data-beat-until')) {
        var bu = parseInt(el.getAttribute('data-beat-until'), 10);
        if (Number.isFinite(bu) && beat > bu) visible = false;
      }
      if (el.hasAttribute('data-beat-only')) {
        var bo = parseInt(el.getAttribute('data-beat-only'), 10);
        if (Number.isFinite(bo) && beat !== bo) visible = false;
      }

      var dimmed = false;
      if (el.hasAttribute('data-dim-after')) {
        var da = parseInt(el.getAttribute('data-dim-after'), 10);
        if (visible && Number.isFinite(da) && beat > da) dimmed = true;
      }

      el.classList.toggle('bd-visible', visible);
      el.classList.toggle('bd-hidden', !visible);
      el.classList.toggle('bd-dimmed', dimmed);
    }

    // SVG Edges with data-draw-beat
    var edges = root.querySelectorAll('.bd-edge[data-draw-beat]');
    for (var j = 0; j < edges.length; j++) {
      var edge = edges[j];
      var drawBeat = parseInt(edge.getAttribute('data-draw-beat'), 10) || 1;
      var len = parseFloat(edge.dataset.edgeLength || '300');
      var shouldDraw = isActive && beat >= drawBeat;

      if (direction !== 'forward' || !isActive || prefersReducedMotion()) {
        edge.style.transition = 'none';
        edge.style.strokeDashoffset = shouldDraw ? '0' : String(len);
        edge.style.opacity = shouldDraw ? '1' : '0';
        edge.getBoundingClientRect();
        edge.style.transition = '';
      } else {
        edge.style.opacity = shouldDraw ? '1' : '0';
        edge.style.strokeDashoffset = shouldDraw ? '0' : String(len);
      }
    }

    // Crash elements with data-crash-beat
    var crashes = root.querySelectorAll('[data-crash-beat], .bd-crash');
    for (var c = 0; c < crashes.length; c++) {
      var crashEl = crashes[c];
      var crashBeatAttr = crashEl.getAttribute('data-crash-beat');
      if (crashBeatAttr === null) continue;
      var crashBeat = parseInt(crashBeatAttr, 10) || 1;
      var shouldCrash = isActive && beat >= crashBeat;
      var wasCrashed = crashEl.classList.contains('bd-crashed');

      crashEl.classList.toggle('bd-crashed', shouldCrash);
      if (shouldCrash && !wasCrashed && direction === 'forward' && !prefersReducedMotion()) {
        crashEl.classList.remove('bd-crash-animate');
        crashEl.getBoundingClientRect();
        crashEl.classList.add('bd-crash-animate');
      } else if (!shouldCrash) {
        crashEl.classList.remove('bd-crash-animate');
      }
    }

    updateCountupsForScene(sceneObj, isActive, direction);
  }

  function applyState(direction) {
    if (scenes.length === 0) return;

    var activeObj = scenes[currentScene - 1];
    document.documentElement.setAttribute('data-scene', String(currentScene));
    document.documentElement.setAttribute('data-beat', String(currentBeat));

    for (var i = 0; i < scenes.length; i++) {
      var s = scenes[i];
      var isActive = s.index === currentScene;
      s.el.classList.toggle('is-active', isActive);
      s.el.setAttribute('aria-hidden', isActive ? 'false' : 'true');

      if (isActive) {
        applySceneBeats(s, currentBeat, true, direction);
      } else {
        // Keep inactive scenes cleanly reset to beat 0/1 state without animating
        applySceneBeats(s, 0, false, 'jump');
      }
    }

    if (progressFillEl) {
      var total = scenes.length;
      var pct = total > 1
        ? ((currentScene - 1 + (currentBeat - 1) / Math.max(1, activeObj.maxBeat)) / (total - 1)) * 100
        : (currentBeat / Math.max(1, activeObj.maxBeat)) * 100;
      progressFillEl.style.width = clamp(pct, 0, 100).toFixed(2) + '%';
    }

    if (counterEl) {
      counterEl.textContent = currentScene + ' / ' + scenes.length +
        (activeObj.maxBeat > 1 ? ' · ' + currentBeat + '/' + activeObj.maxBeat : '');
    }

    if (isOverviewOpen) renderOverview();
    if (isDebugOpen) renderDebugHud();

    broadcastState();
  }

  /* ---------- Routing (#scene.beat) ---------- */

  function parseHash(hashStr) {
    var clean = String(hashStr || window.location.hash || '').trim();
    var match = clean.match(/^#?(\d+)(?:\.(\d+))?$/);
    if (!match) {
      return { scene: 1, beat: 1, valid: false };
    }
    var s = parseInt(match[1], 10);
    var b = match[2] ? parseInt(match[2], 10) : 1;
    return { scene: s, beat: b, valid: true };
  }

  function syncHash(scene, beat, replace) {
    var targetHash = '#' + scene + '.' + beat;
    if (window.location.hash === targetHash) return;
    if (replace && window.history && typeof window.history.replaceState === 'function') {
      try {
        window.history.replaceState(null, '', targetHash);
        return;
      } catch (_) {
        // Fallback below
      }
    }
    suppressNextHashChange = true;
    window.location.hash = targetHash;
  }

  function goTo(sceneNum, beatNum, direction, replaceHistory) {
    if (scenes.length === 0) return;
    var s = clamp(Math.floor(Number(sceneNum) || 1), 1, scenes.length);
    var maxB = scenes[s - 1].maxBeat;
    var b = clamp(Math.floor(Number(beatNum) || 1), 1, maxB);

    var dir = direction;
    if (!dir) {
      if (s === currentScene && b === currentBeat + 1) dir = 'forward';
      else if (s === currentScene + 1 && b === 1) dir = 'forward';
      else if (s < currentScene || (s === currentScene && b < currentBeat)) dir = 'backward';
      else dir = 'jump';
    }

    currentScene = s;
    currentBeat = b;
    syncHash(currentScene, currentBeat, Boolean(replaceHistory));
    applyState(dir);
  }

  function advance() {
    if (scenes.length === 0) return;
    var maxB = scenes[currentScene - 1].maxBeat;
    if (currentBeat < maxB) {
      goTo(currentScene, currentBeat + 1, 'forward');
    } else if (currentScene < scenes.length) {
      goTo(currentScene + 1, 1, 'forward');
    }
  }

  function retreat() {
    if (scenes.length === 0) return;
    if (currentBeat > 1) {
      goTo(currentScene, currentBeat - 1, 'backward');
    } else if (currentScene > 1) {
      var prevMax = scenes[currentScene - 2].maxBeat;
      goTo(currentScene - 1, prevMax, 'backward');
    }
  }

  function handleHashChange() {
    if (suppressNextHashChange) {
      suppressNextHashChange = false;
      return;
    }
    var parsed = parseHash(window.location.hash);
    goTo(parsed.scene, parsed.beat, 'jump', false);
  }

  /* ---------- Overlays: Overview, Blackout, Debug HUD ---------- */

  function ensureOverlays() {
    var host = viewportEl || document.body;

    overviewEl = document.createElement('div');
    overviewEl.className = 'bd-overview';
    overviewEl.setAttribute('role', 'dialog');
    overviewEl.setAttribute('aria-label', 'Slide Overview');
    overviewEl.innerHTML =
      '<div class="bd-overview-header">' +
        '<h2 class="bd-overview-title">Slide Overview</h2>' +
        '<span class="bd-overview-hint">Click a card to jump · Esc or O to close</span>' +
      '</div>' +
      '<div class="bd-overview-grid"></div>';
    overviewGridEl = overviewEl.querySelector('.bd-overview-grid');
    host.appendChild(overviewEl);

    blackoutEl = document.createElement('div');
    blackoutEl.className = 'bd-blackout';
    blackoutEl.setAttribute('aria-hidden', 'true');
    host.appendChild(blackoutEl);

    debugHudEl = document.createElement('div');
    debugHudEl.className = 'bd-debug-hud';
    debugHudEl.setAttribute('aria-live', 'polite');
    host.appendChild(debugHudEl);
  }

  function renderOverview() {
    if (!overviewGridEl) return;
    overviewGridEl.innerHTML = '';
    scenes.forEach(function (s) {
      var card = document.createElement('button');
      card.type = 'button';
      card.className = 'bd-overview-card' + (s.index === currentScene ? ' is-current' : '');
      card.setAttribute('data-no-advance', 'true');
      card.innerHTML =
        '<div class="bd-overview-meta">' +
          '<span>Scene ' + s.index + (s.kicker ? ' · ' + escapeHtml(s.kicker) : '') + '</span>' +
          '<span>' + s.maxBeat + (s.maxBeat === 1 ? ' beat' : ' beats') + '</span>' +
        '</div>' +
        '<div class="bd-overview-card-title">' + escapeHtml(s.title) + '</div>' +
        (s.notes ? '<div class="bd-overview-card-notes">' + escapeHtml(s.notes) + '</div>' : '');

      card.addEventListener('click', function (ev) {
        ev.stopPropagation();
        toggleOverview(false);
        goTo(s.index, 1, 'jump');
      });
      overviewGridEl.appendChild(card);
    });
  }

  function toggleOverview(force) {
    isOverviewOpen = typeof force === 'boolean' ? force : !isOverviewOpen;
    if (isOverviewOpen) {
      renderOverview();
    }
    if (overviewEl) {
      overviewEl.classList.toggle('is-open', isOverviewOpen);
    }
  }

  function toggleBlackout(force) {
    isBlackoutOpen = typeof force === 'boolean' ? force : !isBlackoutOpen;
    if (blackoutEl) {
      blackoutEl.classList.toggle('is-open', isBlackoutOpen);
    }
    broadcastState();
  }

  function renderDebugHud() {
    if (!debugHudEl) return;
    var activeObj = scenes[currentScene - 1];
    var theme = document.documentElement.getAttribute('data-theme') || 'editorial_ink';
    debugHudEl.innerHTML =
      '<div class="bd-debug-row"><span><strong>Beatdeck Debug</strong></span><span>' + escapeHtml(CLIENT_ID) + '</span></div>' +
      '<div class="bd-debug-row"><span>Theme</span><span>' + escapeHtml(theme) + '</span></div>' +
      '<div class="bd-debug-row"><span>Scene</span><span>' + currentScene + ' / ' + scenes.length + '</span></div>' +
      '<div class="bd-debug-row"><span>Beat</span><span>' + currentBeat + ' / ' + (activeObj ? activeObj.maxBeat : 1) + '</span></div>' +
      '<div class="bd-debug-row"><span>Stage Scale</span><span>' + currentScale.toFixed(4) + '</span></div>' +
      '<div class="bd-debug-row"><span>Hash</span><span>#' + currentScene + '.' + currentBeat + '</span></div>' +
      '<div class="bd-debug-row"><span>Sync</span><span>' + (bc ? 'BroadcastChannel + LS' : 'localStorage') + '</span></div>';
  }

  function toggleDebug(force) {
    isDebugOpen = typeof force === 'boolean' ? force : !isDebugOpen;
    if (isDebugOpen) renderDebugHud();
    if (debugHudEl) debugHudEl.classList.toggle('is-open', isDebugOpen);
  }

  function toggleFullscreen() {
    if (!document.fullscreenElement) {
      var target = document.documentElement;
      if (target.requestFullscreen) {
        target.requestFullscreen().catch(function () {});
      }
    } else if (document.exitFullscreen) {
      document.exitFullscreen().catch(function () {});
    }
  }

  function openPresenter() {
    var url = 'presenter.html' + window.location.hash;
    window.open(url, 'beatdeck-presenter', 'width=1360,height=840,menubar=no,toolbar=no');
  }

  /* ---------- Sync: BroadcastChannel + localStorage ---------- */

  function buildSyncPayload() {
    var activeObj = scenes[currentScene - 1] || {};
    var nextObj = scenes[currentScene] || null;
    return {
      type: 'state',
      scene: currentScene,
      beat: currentBeat,
      totalScenes: scenes.length,
      maxBeat: activeObj.maxBeat || 1,
      title: activeObj.title || '',
      kicker: activeObj.kicker || '',
      notes: activeObj.notes || '',
      nextTitle: nextObj ? nextObj.title : '',
      nextKicker: nextObj ? nextObj.kicker : '',
      theme: document.documentElement.getAttribute('data-theme') || 'editorial_ink',
      blackout: isBlackoutOpen,
      scenesMeta: scenes.map(function (s) {
        return {
          index: s.index,
          title: s.title,
          kicker: s.kicker,
          notes: s.notes,
          maxBeat: s.maxBeat
        };
      }),
      senderId: CLIENT_ID,
      ts: Date.now()
    };
  }

  function broadcastState() {
    var payload = buildSyncPayload();
    if (bc) {
      try {
        bc.postMessage(payload);
      } catch (_) {}
    }
    try {
      window.localStorage.setItem(STORAGE_STATE_KEY, JSON.stringify(payload));
    } catch (_) {}
  }

  function handleSyncCommand(msg) {
    if (!msg || msg.senderId === CLIENT_ID) return;
    if (msg.ts && msg.ts <= lastCmdTs) return;
    if (msg.ts) lastCmdTs = msg.ts;

    if (msg.type === 'request-sync') {
      broadcastState();
      return;
    }

    if (msg.type !== 'command') return;

    switch (msg.action) {
      case 'next':
        advance();
        break;
      case 'prev':
        retreat();
        break;
      case 'goto':
        goTo(msg.scene, msg.beat || 1, 'jump');
        break;
      case 'blackout':
        toggleBlackout(typeof msg.value === 'boolean' ? msg.value : undefined);
        break;
      case 'overview':
        toggleOverview(typeof msg.value === 'boolean' ? msg.value : undefined);
        break;
      default:
        break;
    }
  }

  function initSync() {
    if (typeof window.BroadcastChannel === 'function') {
      try {
        bc = new BroadcastChannel(SYNC_CHANNEL_NAME);
        bc.onmessage = function (ev) {
          handleSyncCommand(ev.data);
        };
      } catch (_) {
        bc = null;
      }
    }

    window.addEventListener('storage', function (ev) {
      if (ev.key === STORAGE_CMD_KEY && ev.newValue) {
        try {
          handleSyncCommand(JSON.parse(ev.newValue));
        } catch (_) {}
      }
    });
  }

  /* ---------- Input Listeners ---------- */

  function isEditableTarget(target) {
    if (!target) return false;
    var tag = (target.tagName || '').toLowerCase();
    return tag === 'input' || tag === 'textarea' || tag === 'select' || target.isContentEditable;
  }

  function onKeyDown(ev) {
    if (isEditableTarget(ev.target)) return;
    if (ev.ctrlKey || ev.metaKey || ev.altKey) return;

    var key = ev.key;

    if (key === 'Escape') {
      if (isBlackoutOpen) {
        ev.preventDefault();
        toggleBlackout(false);
        return;
      }
      if (isOverviewOpen) {
        ev.preventDefault();
        toggleOverview(false);
        return;
      }
      if (isDebugOpen) {
        ev.preventDefault();
        toggleDebug(false);
        return;
      }
      return;
    }

    if (key === 'b' || key === 'B') {
      ev.preventDefault();
      toggleBlackout();
      return;
    }

    if (key === 'o' || key === 'O') {
      ev.preventDefault();
      toggleOverview();
      return;
    }

    if (key === 'p' || key === 'P') {
      ev.preventDefault();
      openPresenter();
      return;
    }

    if (key === 'f' || key === 'F') {
      ev.preventDefault();
      toggleFullscreen();
      return;
    }

    if (key === 'd' || key === 'D') {
      ev.preventDefault();
      toggleDebug();
      return;
    }

    if (isOverviewOpen || isBlackoutOpen) return;

    if (key === 'ArrowRight' || key === ' ' || key === 'PageDown') {
      ev.preventDefault();
      advance();
      return;
    }

    if (key === 'ArrowLeft' || key === 'PageUp') {
      ev.preventDefault();
      retreat();
      return;
    }

    if (key === 'Home') {
      ev.preventDefault();
      goTo(1, 1, 'jump');
      return;
    }

    if (key === 'End') {
      ev.preventDefault();
      var lastScene = scenes.length;
      var lastBeat = scenes[lastScene - 1] ? scenes[lastScene - 1].maxBeat : 1;
      goTo(lastScene, lastBeat, 'jump');
      return;
    }

    if (key >= '1' && key <= '9') {
      var n = parseInt(key, 10);
      if (n <= scenes.length) {
        ev.preventDefault();
        goTo(n, 1, 'jump');
      }
    }
  }

  function onStageClick(ev) {
    if (isOverviewOpen || isBlackoutOpen) return;
    if (ev.button !== 0) return;
    var sel = window.getSelection ? window.getSelection().toString() : '';
    if (sel && sel.length > 0) return;

    var interactive = ev.target.closest('a, button, input, select, textarea, label, [data-no-advance]');
    if (interactive) return;

    advance();
  }

  /* ---------- Bootstrap ---------- */

  function bootstrap() {
    viewportEl = document.querySelector('.bd-viewport');
    stageEl = document.querySelector('.bd-stage');
    if (!stageEl) return;

    initSync();
    initScenes();
    updateStageScale();

    var initial = parseHash(window.location.hash);
    goTo(initial.scene, initial.beat, 'jump', true);

    window.addEventListener('resize', updateStageScale);
    window.addEventListener('hashchange', handleHashChange);
    document.addEventListener('keydown', onKeyDown);
    document.addEventListener('fullscreenchange', updateStageScale);
    stageEl.addEventListener('click', onStageClick);

    window.Beatdeck = {
      next: advance,
      prev: retreat,
      goTo: function (s, b) { goTo(s, b || 1, 'jump'); },
      setTheme: function (t) {
        var applied = applyTheme(t);
        if (isDebugOpen) renderDebugHud();
        broadcastState();
        return applied;
      },
      toggleOverview: toggleOverview,
      toggleBlackout: toggleBlackout,
      toggleDebug: toggleDebug,
      openPresenter: openPresenter,
      getState: function () {
        var activeObj = scenes[currentScene - 1] || {};
        return {
          scene: currentScene,
          beat: currentBeat,
          totalScenes: scenes.length,
          maxBeat: activeObj.maxBeat || 1,
          theme: document.documentElement.getAttribute('data-theme') || 'editorial_ink',
          blackout: isBlackoutOpen,
          overview: isOverviewOpen,
          scale: currentScale
        };
      }
    };
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', bootstrap);
  } else {
    bootstrap();
  }
})();
