/* Full-screen viewer for figures: wheel or pinch to zoom, drag to move, double-click to zoom
   in, buttons for zoom in, zoom out and reset, Esc to close. The figure is SVG, and the image is
   resized (not CSS-scaled) at each zoom level, so it is redrawn sharp at every size. */
(function () {
  'use strict';
  var MAX = 8;
  function setup(overlay) {
    var stage = overlay.querySelector('.zoom-stage'), img = stage.querySelector('img'), pct = overlay.querySelector('.zoom-pct');
    var natW = parseFloat(img.getAttribute('width')) || 1473, natH = parseFloat(img.getAttribute('height')) || 832;
    var S = { k: 1, x: 0, y: 0, w: 0, h: 0, pointers: {}, pinch: null, opener: null };
    function box() { return stage.getBoundingClientRect(); }
    function fit() {
      var r = box(), s = Math.min((r.width - 40) / natW, (r.height - 40) / natH);
      S.w = natW * s; S.h = natH * s; S.k = 1; apply(true);
    }
    function apply(centre) {
      var r = box(), w = S.w * S.k, h = S.h * S.k;
      if (centre || w <= r.width) { S.x = w <= r.width ? (r.width - w) / 2 : Math.min(0, Math.max(r.width - w, S.x)); } else { S.x = Math.min(0, Math.max(r.width - w, S.x)); }
      if (centre || h <= r.height) { S.y = h <= r.height ? (r.height - h) / 2 : Math.min(0, Math.max(r.height - h, S.y)); } else { S.y = Math.min(0, Math.max(r.height - h, S.y)); }
      img.style.width = w + 'px'; img.style.height = h + 'px';
      img.style.left = S.x + 'px'; img.style.top = S.y + 'px';
      if (pct) { pct.textContent = Math.round(S.k * 100) + '%'; }
    }
    function zoomAt(cx, cy, factor) {
      var nk = Math.min(MAX, Math.max(1, S.k * factor));
      if (Math.abs(nk - S.k) < 1e-6) { return; }
      S.x = cx - (cx - S.x) * nk / S.k; S.y = cy - (cy - S.y) * nk / S.k; S.k = nk; apply(false);
    }
    function local(e) { var r = box(); return { x: e.clientX - r.left, y: e.clientY - r.top }; }
    function pts() { return Object.keys(S.pointers).map(function (k) { return S.pointers[k]; }); }
    stage.addEventListener('wheel', function (e) { e.preventDefault(); var p = local(e); zoomAt(p.x, p.y, Math.exp(-e.deltaY * 0.0018)); }, { passive: false });
    stage.addEventListener('pointerdown', function (e) {
      try { stage.setPointerCapture(e.pointerId); } catch (err) { /* older browsers */ }
      S.pointers[e.pointerId] = local(e);
      var p = pts();
      if (p.length === 2) { S.pinch = { d: Math.hypot(p[0].x - p[1].x, p[0].y - p[1].y) || 1, k: S.k }; }
      stage.classList.add('is-dragging');
    });
    stage.addEventListener('pointermove', function (e) {
      if (!S.pointers[e.pointerId]) { return; }
      var prev = S.pointers[e.pointerId], now = local(e);
      S.pointers[e.pointerId] = now;
      var p = pts();
      if (p.length === 1) { S.x += now.x - prev.x; S.y += now.y - prev.y; apply(false); }
      else if (p.length === 2 && S.pinch) {
        var d = Math.hypot(p[0].x - p[1].x, p[0].y - p[1].y);
        zoomAt((p[0].x + p[1].x) / 2, (p[0].y + p[1].y) / 2, (S.pinch.k * d / S.pinch.d) / S.k);
      }
    });
    function release(e) { delete S.pointers[e.pointerId]; if (pts().length < 2) { S.pinch = null; } if (!pts().length) { stage.classList.remove('is-dragging'); } }
    stage.addEventListener('pointerup', release);
    stage.addEventListener('pointercancel', release);
    stage.addEventListener('dblclick', function (e) { var p = local(e); zoomAt(p.x, p.y, S.k < 2 ? 2.5 : 1 / S.k); });
    overlay.querySelectorAll('[data-zoom]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var r = box(), act = btn.getAttribute('data-zoom');
        if (act === 'in') { zoomAt(r.width / 2, r.height / 2, 1.5); }
        else if (act === 'out') { zoomAt(r.width / 2, r.height / 2, 1 / 1.5); }
        else if (act === 'reset') { fit(); }
        else if (act === 'close') { close(); }
      });
    });
    function onKey(e) {
      if (overlay.hidden) { return; }
      var r = box();
      if (e.key === 'Escape') { close(); }
      else if (e.key === '+' || e.key === '=') { zoomAt(r.width / 2, r.height / 2, 1.5); }
      else if (e.key === '-' || e.key === '_') { zoomAt(r.width / 2, r.height / 2, 1 / 1.5); }
      else if (e.key === '0') { fit(); }
      else { return; }
      e.preventDefault();
    }
    function open(opener) {
      S.opener = opener; overlay.hidden = false;
      document.documentElement.classList.add('zoom-open');
      document.addEventListener('keydown', onKey);
      window.addEventListener('resize', fit);
      fit();
      var c = overlay.querySelector('[data-zoom="close"]'); if (c) { c.focus(); }
    }
    function close() {
      overlay.hidden = true;
      document.documentElement.classList.remove('zoom-open');
      document.removeEventListener('keydown', onKey);
      window.removeEventListener('resize', fit);
      if (S.opener) { S.opener.focus(); }
    }
    return { open: open };
  }
  document.querySelectorAll('.zoom-overlay').forEach(function (overlay) {
    var viewer = setup(overlay);
    document.querySelectorAll('[data-zoom-target="' + overlay.id + '"]').forEach(function (btn) {
      btn.addEventListener('click', function () { viewer.open(btn); });
    });
  });
})();
