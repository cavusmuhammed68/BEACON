/* Animated walkthrough of the BEACON architecture figure.
   Each step lights up named parts of the inline SVG, dims the rest, draws problem-to-solution
   arrows and shows a plain-language explanation. Auto-plays while visible; pauses on request.
   Click any box to jump to the step that explains it. Steps come from the page (translated). */
(function () {
  'use strict';
  var NS = 'http://www.w3.org/2000/svg';
  var reduceMotion = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  document.querySelectorAll('.story').forEach(function (root) {
    var svg = root.querySelector('.story-stage svg');
    if (!svg) { return; }
    var steps = Array.prototype.slice.call(root.querySelectorAll('.story-step'));
    var dots = Array.prototype.slice.call(root.querySelectorAll('.story-dots button'));
    var parts = Array.prototype.slice.call(svg.querySelectorAll('.part'));
    var count = root.querySelector('.story-count'), bar = root.querySelector('.story-progress span');
    var playBtn = root.querySelector('[data-story="play"]'), pauseBtn = root.querySelector('[data-story="pause"]');
    var tip = root.querySelector('.story-tip'), stage = root.querySelector('.story-stage');
    var S = { i: 0, playing: !reduceMotion && root.getAttribute('data-autoplay') === 'true', visible: false, timer: null };

    // overlay layers: arrows and the step badge sit above the figure
    var defs = svg.querySelector('defs') || svg.insertBefore(document.createElementNS(NS, 'defs'), svg.firstChild);
    var marker = document.createElementNS(NS, 'marker');
    marker.setAttribute('id', 'story-head'); marker.setAttribute('viewBox', '0 0 10 10'); marker.setAttribute('refX', '7');
    marker.setAttribute('refY', '5'); marker.setAttribute('markerWidth', '5'); marker.setAttribute('markerHeight', '5'); marker.setAttribute('orient', 'auto');
    var head = document.createElementNS(NS, 'path'); head.setAttribute('d', 'M0,0 L10,5 L0,10 z'); head.setAttribute('class', 'story-head');
    marker.appendChild(head); defs.appendChild(marker);
    var linkLayer = document.createElementNS(NS, 'g'); linkLayer.setAttribute('class', 'story-links'); svg.appendChild(linkLayer);
    var badge = document.createElementNS(NS, 'g'); badge.setAttribute('class', 'story-badge'); badge.style.display = 'none';
    badge.innerHTML = '<circle r="17"/><text text-anchor="middle" dy="7"></text>';
    svg.appendChild(badge);

    // the step that first explains each part (for click-to-jump and the hover label)
    var explains = {};
    steps.forEach(function (st, j) {
      st.getAttribute('data-focus').split(' ').forEach(function (id) { if (id !== 'all' && explains[id] === undefined && !/^(risk-panel|chev-|down-|arrow-)/.test(id)) { explains[id] = j; } });
    });

    function box(id) { var el = svg.getElementById ? svg.getElementById(id) : svg.querySelector('#' + id); return el ? el.getBBox() : null; }
    function linkPath(a, b) {
      var x1, y1, x2, y2, c1x, c1y, c2x, c2y;
      if (b.y > a.y + a.height - 4) {                                   // target below: leave from the bottom
        x1 = a.x + a.width / 2; y1 = a.y + a.height; x2 = b.x + b.width / 2; y2 = b.y + 4;
        var dy = Math.max(60, (y2 - y1) * 0.5); c1x = x1; c1y = y1 + dy; c2x = x2; c2y = y2 - dy;
      } else {                                                         // target beside: leave from the side
        var right = b.x > a.x; x1 = right ? a.x + a.width : a.x; y1 = a.y + a.height / 2;
        x2 = right ? b.x + 4 : b.x + b.width - 4; y2 = b.y + b.height / 2;
        var dx = Math.max(50, Math.abs(x2 - x1) * 0.45) * (right ? 1 : -1); c1x = x1 + dx; c1y = y1; c2x = x2 - dx; c2y = y2;
      }
      return 'M' + x1 + ',' + y1 + ' C' + c1x + ',' + c1y + ' ' + c2x + ',' + c2y + ' ' + x2 + ',' + y2;
    }
    function drawLinks(spec) {
      while (linkLayer.firstChild) { linkLayer.removeChild(linkLayer.firstChild); }
      (spec || '').split(' ').filter(Boolean).forEach(function (pair, n) {
        var ids = pair.split('>'), a = box(ids[0]), b = box(ids[1]);
        if (!a || !b) { return; }
        var d = linkPath(a, b);
        var halo = document.createElementNS(NS, 'path'); halo.setAttribute('d', d); halo.setAttribute('class', 'story-link-halo');
        var path = document.createElementNS(NS, 'path'); path.setAttribute('d', d); path.setAttribute('class', 'story-link');
        path.setAttribute('marker-end', 'url(#story-head)');
        linkLayer.appendChild(halo); linkLayer.appendChild(path);
        var len = path.getTotalLength();
        [halo, path].forEach(function (p) { p.style.strokeDasharray = len; p.style.strokeDashoffset = len; });
        if (reduceMotion) { [halo, path].forEach(function (p) { p.style.strokeDashoffset = 0; }); return; }
        window.setTimeout(function () {
          [halo, path].forEach(function (p) { p.style.transition = 'stroke-dashoffset 1.1s ease'; p.style.strokeDashoffset = 0; });
          window.setTimeout(function () { path.style.transition = 'none'; path.style.strokeDasharray = ''; path.style.strokeDashoffset = ''; path.classList.add('flowing'); }, 1150);
        }, 350 + n * 300);
      });
    }
    function placeBadge(focus, number) {
      // a work-package panel if the step has one, otherwise the box the step introduces (the last one)
      var panels = focus.filter(function (id) { return /-panel$/.test(id) && id !== 'risk-panel' && id !== 'mid-panel'; });
      var boxes = focus.filter(function (id) { return !/-panel$|^chev-|^down-|^arrow-/.test(id); });
      var target = panels[0] || boxes[boxes.length - 1] || focus[0];
      var b = target && target !== 'all' ? box(target) : null;
      if (!b) { badge.style.display = 'none'; return; }
      badge.querySelector('text').textContent = String(number);
      badge.setAttribute('transform', 'translate(' + (b.x + 4) + ',' + (b.y + 4) + ')');
      badge.style.display = '';
      badge.classList.remove('pop'); void badge.getBBox(); badge.classList.add('pop');
    }
    function show(i) {
      S.i = (i + steps.length) % steps.length;
      var st = steps[S.i], focus = st.getAttribute('data-focus').split(' '), all = focus[0] === 'all';
      steps.forEach(function (s, j) { s.classList.toggle('is-current', j === S.i); });
      dots.forEach(function (d, j) { if (j === S.i) { d.setAttribute('aria-current', 'true'); } else { d.removeAttribute('aria-current'); } });
      if (count) { count.textContent = (S.i + 1) + ' / ' + steps.length; }
      svg.classList.add('story-on');
      parts.forEach(function (p) {
        var on = all || focus.indexOf(p.id) >= 0;
        p.classList.toggle('dim', !on);
        p.classList.toggle('focus', on && !all && !/-panel$/.test(p.id));
      });
      drawLinks(st.getAttribute('data-links'));
      if (all) { badge.style.display = 'none'; } else { placeBadge(focus, S.i); }
      schedule();
    }
    function duration() { var txt = steps[S.i].textContent || ''; return Math.min(14000, 4200 + txt.length * 38); }
    function schedule() {
      window.clearTimeout(S.timer);
      if (bar) { bar.style.transition = 'none'; bar.style.width = '0%'; }
      if (!S.playing || !S.visible) { return; }
      var ms = duration();
      if (bar) { void bar.offsetWidth; bar.style.transition = 'width ' + ms + 'ms linear'; bar.style.width = '100%'; }
      S.timer = window.setTimeout(function () { show(S.i + 1); }, ms);
    }
    function setPlaying(on) {
      S.playing = on;
      if (playBtn) { playBtn.hidden = on; } if (pauseBtn) { pauseBtn.hidden = !on; }
      schedule();
    }
    root.querySelectorAll('[data-story]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var act = btn.getAttribute('data-story');
        if (act === 'play') { setPlaying(true); (pauseBtn || btn).focus(); }
        else if (act === 'pause') { setPlaying(false); (playBtn || btn).focus(); }
        else if (act === 'next') { setPlaying(false); show(S.i + 1); }
        else if (act === 'prev') { setPlaying(false); show(S.i - 1); }
      });
    });
    dots.forEach(function (d) { d.addEventListener('click', function () { setPlaying(false); show(parseInt(d.getAttribute('data-step'), 10)); }); });
    parts.forEach(function (p) {
      if (explains[p.id] === undefined) { return; }
      p.addEventListener('click', function () { setPlaying(false); show(explains[p.id]); });
      p.addEventListener('mouseenter', function (e) {
        p.classList.add('hover');
        if (!tip) { return; }
        tip.textContent = (steps[explains[p.id]].querySelector('h3') || {}).textContent || '';
        tip.hidden = false; moveTip(e);
      });
      p.addEventListener('mousemove', moveTip);
      p.addEventListener('mouseleave', function () { p.classList.remove('hover'); if (tip) { tip.hidden = true; } });
    });
    function moveTip(e) {
      if (!tip || tip.hidden) { return; }
      var r = stage.getBoundingClientRect();
      tip.style.left = Math.min(r.width - tip.offsetWidth - 8, Math.max(8, e.clientX - r.left + 14)) + 'px';
      tip.style.top = Math.max(8, e.clientY - r.top + 16) + 'px';
    }
    root.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') { setPlaying(false); show(S.i + 1); e.preventDefault(); }
      else if (e.key === 'ArrowLeft') { setPlaying(false); show(S.i - 1); e.preventDefault(); }
    });
    if (window.IntersectionObserver) {
      new IntersectionObserver(function (entries) { S.visible = entries[0].isIntersecting; schedule(); }, { threshold: 0.35 }).observe(stage);
    } else { S.visible = true; }
    setPlaying(S.playing);
    show(0);
  });
})();
