/* ============================================================
   Svfear portfolio — interaction layer
   Section spy, reveal,
   proof counters, card spotlight, copy actions, write-up
   search and filtering, reading time.

   No dependencies. Everything degrades to plain content.
   ============================================================ */
(function () {
  'use strict';

  var doc = document;
  doc.documentElement.classList.add('js');
  var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var hasIO = 'IntersectionObserver' in window;

  function $(sel, ctx) { return (ctx || doc).querySelector(sel); }
  function $$(sel, ctx) { return Array.prototype.slice.call((ctx || doc).querySelectorAll(sel)); }

  /* ---------------------------------------------------------
     Toast
     --------------------------------------------------------- */
  var toastEl = null;
  var toastTimer = null;
  function toast(msg) {
    if (!toastEl) {
      toastEl = doc.createElement('div');
      toastEl.className = 'toast';
      toastEl.setAttribute('role', 'status');
      doc.body.appendChild(toastEl);
    }
    toastEl.textContent = msg;
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.classList.remove('show'); }, 2400);
  }

  /* ---------------------------------------------------------
     Clipboard (with a fallback for non-secure contexts)
     --------------------------------------------------------- */
  function copyText(text, okMsg) {
    function done() { toast(okMsg || 'Copied'); }
    function fallback() {
      var ta = doc.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.top = '-1000px';
      doc.body.appendChild(ta);
      ta.select();
      var ok = false;
      try { ok = doc.execCommand('copy'); } catch (e) { ok = false; }
      doc.body.removeChild(ta);
      toast(ok ? (okMsg || 'Copied') : 'Copy blocked by the browser');
    }
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(done, fallback);
    } else {
      fallback();
    }
  }

  /* ---------------------------------------------------------
     Section spy for the top nav
     --------------------------------------------------------- */
  (function sectionSpy() {
    var links = $$('.nav-links a[href^="#"]');
    if (!links.length || !hasIO) return;
    var byId = {};
    links.forEach(function (a) {
      var id = a.getAttribute('href').slice(1);
      var section = doc.getElementById(id);
      if (section) byId[id] = a;
    });
    var ids = Object.keys(byId);
    if (!ids.length) return;
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        links.forEach(function (a) { a.removeAttribute('aria-current'); });
        var active = byId[entry.target.id];
        if (active) active.setAttribute('aria-current', 'true');
      });
    }, { rootMargin: '-45% 0px -50% 0px', threshold: 0 });
    ids.forEach(function (id) { spy.observe(doc.getElementById(id)); });
  })();

  /* ---------------------------------------------------------
     Reveal on scroll
     --------------------------------------------------------- */
  (function reveal() {
    if (!hasIO || reduced) return;
    var groups = [
      '.about-grid > *',
      '.exp-list > .exp-item',
      '.projects-grid > .project-card',
      '.htb-card',
      '.skills-grid > .skill-card',
      '.wu-grid > li',
      '.contact-inner > *'
    ];
    groups.forEach(function (sel) {
      $$(sel).forEach(function (el, i) {
        el.classList.add('reveal');
        el.style.setProperty('--d', Math.min(i, 7) * 70 + 'ms');
      });
    });
    $$('.section-title, .section-tag').forEach(function (el) { el.classList.add('reveal'); });

    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('in');
        io.unobserve(entry.target);
      });
    }, { rootMargin: '0px 0px -6% 0px', threshold: 0.05 });

    $$('.reveal').forEach(function (el) { io.observe(el); });
  })();

  /* ---------------------------------------------------------
     Proof counters
     --------------------------------------------------------- */
  (function counters() {
    var els = $$('[data-count]');
    if (!els.length) return;
    function run(el) {
      var target = parseFloat(el.getAttribute('data-count'));
      var suffix = el.getAttribute('data-suffix') || '';
      if (isNaN(target)) return;
      var dur = 1100;
      var start = null;
      function frame(now) {
        if (start === null) start = now;
        var t = Math.min(1, (now - start) / dur);
        var eased = 1 - Math.pow(1 - t, 3);
        el.textContent = Math.round(target * eased) + suffix;
        if (t < 1) window.requestAnimationFrame(frame);
        else el.textContent = target + suffix;
      }
      window.requestAnimationFrame(frame);
    }
    if (reduced || !hasIO) return;
    var co = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        run(entry.target);
        co.unobserve(entry.target);
      });
    }, { threshold: 0.6 });
    els.forEach(function (el) { co.observe(el); });
  })();

  /* ---------------------------------------------------------
     Pointer spotlight on cards
     --------------------------------------------------------- */
  if (window.matchMedia && window.matchMedia('(hover: hover)').matches) {
    $$('.project-card, .wu-card, .skill-card').forEach(function (card) {
      card.addEventListener('pointermove', function (e) {
        var r = card.getBoundingClientRect();
        card.style.setProperty('--mx', (e.clientX - r.left) + 'px');
        card.style.setProperty('--my', (e.clientY - r.top) + 'px');
      });
    });
  }

  /* ---------------------------------------------------------
     Copy buttons
     --------------------------------------------------------- */
  $$('[data-copy]').forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      e.preventDefault();
      copyText(btn.getAttribute('data-copy'), btn.getAttribute('data-copy-msg') || 'Copied to clipboard');
    });
  });

  /* ---------------------------------------------------------
     Reading time (article pages)
     --------------------------------------------------------- */
  (function readingTime() {
    var slot = $('.site-bar-read');
    if (!slot) return;
    var body = $('article') || $('main') || $('.container') || doc.body;
    var words = (body.textContent || '').trim().split(/\s+/).length;
    var mins = Math.max(1, Math.round(words / 220));
    slot.textContent = '~' + mins + ' min read';
  })();

  /* ---------------------------------------------------------
     Previous / next write-up
     --------------------------------------------------------- */
  (function postNav() {
    var ORDER = [
      { href: 'web-pen-methedology.html', title: 'Web Penetration Testing Methodology' },
      { href: 'htb-footprinting-lab-hard.html', title: 'Footprinting Lab (Hard)' },
      { href: 'htb-footprinting-lab-medium.html', title: 'Footprinting Lab (Medium)' },
      { href: 'information-gathering-web-skill-assessment.html', title: 'Information Gathering Skills Assessment' },
      { href: 'cowboyhacker.html', title: 'CowBoyHacker' },
      { href: 'fowsniff.html', title: 'FowSniff' },
      { href: 'learn-cybersec.html', title: 'Learn Cybersecurity: A Getting Started Guide' }
    ];
    var here = window.location.pathname.split('/').pop();
    var i = -1;
    for (var k = 0; k < ORDER.length; k++) { if (ORDER[k].href === here) { i = k; break; } }
    if (i < 0) return;

    var prev = i > 0 ? ORDER[i - 1] : null;
    var next = i < ORDER.length - 1 ? ORDER[i + 1] : null;

    var nav = doc.createElement('nav');
    nav.className = 'post-nav';
    nav.setAttribute('aria-label', 'More write-ups');

    function card(item, cls, label) {
      if (!item) {
        var empty = doc.createElement('div');
        empty.className = 'pn-empty';
        return empty;
      }
      var a = doc.createElement('a');
      a.className = cls;
      a.href = item.href;
      a.innerHTML = '<span class="pn-k">' + label + '</span><span class="pn-t"></span>';
      a.querySelector('.pn-t').textContent = item.title;
      return a;
    }

    nav.appendChild(card(prev, 'pn-prev', 'Previous'));
    nav.appendChild(card(next, 'pn-next', 'Next'));

    var footer = doc.querySelector('footer');
    if (footer && footer.parentNode) footer.parentNode.insertBefore(nav, footer);
    else doc.body.appendChild(nav);
  })();

  /* ---------------------------------------------------------
     Write-up search and filters
     --------------------------------------------------------- */
  (function writeupFilters() {
    var grid = doc.getElementById('wu-grid');
    if (!grid) return;

    var items = $$('li', grid).filter(function (li) { return !li.classList.contains('wu-empty'); });
    if (!items.length) return;

    var chips = $$('.wu-chip');
    var countEl = doc.getElementById('wu-count');
    var filterRow = doc.querySelector('.wu-filters');
    var state = { cat: 'All', tag: '', q: '' };

    // search row
    var controls = doc.createElement('div');
    controls.className = 'wu-controls';
    controls.innerHTML =
      '<label class="wu-search">' +
      '<span class="wu-search-icon" aria-hidden="true">&#9906;</span>' +
      '<input type="search" id="wu-q" placeholder="Search title, summary or tag" autocomplete="off" spellcheck="false" aria-label="Search write-ups">' +
      '<span class="wu-kbd" aria-hidden="true">/</span>' +
      '</label>' +
      '<button type="button" class="wu-clear" id="wu-clear" hidden>Reset</button>';
    filterRow.parentNode.insertBefore(controls, filterRow);

    var input = doc.getElementById('wu-q');
    var clearBtn = doc.getElementById('wu-clear');

    // tag row
    var tagCounts = {};
    items.forEach(function (li) {
      $$('.wu-tag', li).forEach(function (t) {
        var v = t.textContent.trim();
        tagCounts[v] = (tagCounts[v] || 0) + 1;
      });
    });
    var tags = Object.keys(tagCounts).sort(function (a, b) {
      return tagCounts[b] - tagCounts[a] || a.localeCompare(b);
    }).slice(0, 14);

    var tagRow = doc.createElement('div');
    tagRow.className = 'wu-tagrow';
    tagRow.setAttribute('role', 'group');
    tagRow.setAttribute('aria-label', 'Filter by tag');
    var label = doc.createElement('span');
    label.className = 'wu-tagrow-label';
    label.textContent = 'Tags';
    tagRow.appendChild(label);
    tags.forEach(function (t) {
      var b = doc.createElement('button');
      b.type = 'button';
      b.className = 'wu-tagchip';
      b.textContent = t;
      b.setAttribute('data-tag', t);
      b.setAttribute('aria-pressed', 'false');
      b.addEventListener('click', function () {
        state.tag = state.tag === t ? '' : t;
        apply();
      });
      tagRow.appendChild(b);
    });
    filterRow.parentNode.insertBefore(tagRow, filterRow.nextSibling);

    if (tags.length > 8) {
      var moreBtn = doc.createElement('button');
      moreBtn.type = 'button';
      moreBtn.className = 'wu-tag-more';
      moreBtn.textContent = 'More tags';
      moreBtn.addEventListener('click', function () {
        var open = tagRow.classList.toggle('more');
        moreBtn.textContent = open ? 'Fewer tags' : 'More tags';
      });
      tagRow.appendChild(moreBtn);
    }

    // empty state
    var empty = doc.createElement('li');
    empty.className = 'wu-empty';
    empty.hidden = true;
    empty.innerHTML = 'No write-up matches that. <strong>Reset</strong> the filters to see all of them.';
    grid.appendChild(empty);

    function apply(push) {
      var n = 0;
      var q = state.q;
      items.forEach(function (li) {
        var cat = li.getAttribute('data-cat') || '';
        var text = li.textContent.toLowerCase();
        var okCat = state.cat === 'All' || cat === state.cat;
        var okTag = !state.tag || $$('.wu-tag', li).some(function (t) { return t.textContent.trim() === state.tag; });
        var okQ = !q || text.indexOf(q) > -1;
        var show = okCat && okTag && okQ;
        li.classList.toggle('is-out', !show);
        if (show) n++;
      });

      chips.forEach(function (c) {
        c.setAttribute('aria-pressed', String((c.getAttribute('data-filter') || 'All') === state.cat));
      });
      $$('.wu-tagchip', tagRow).forEach(function (b) {
        b.setAttribute('aria-pressed', String(b.getAttribute('data-tag') === state.tag));
      });

      var filtered = state.cat !== 'All' || state.tag || q;
      if (countEl) {
        countEl.textContent = filtered
          ? n + ' of ' + items.length + ' write-ups'
          : items.length + (items.length === 1 ? ' write-up' : ' write-ups');
      }
      empty.hidden = n !== 0;
      clearBtn.hidden = !filtered;

      if (push !== false && window.history && window.history.replaceState) {
        var params = [];
        if (state.cat !== 'All') params.push('cat=' + encodeURIComponent(state.cat));
        if (state.tag) params.push('tag=' + encodeURIComponent(state.tag));
        if (q) params.push('q=' + encodeURIComponent(q));
        var url = window.location.pathname + (params.length ? '?' + params.join('&') : '');
        window.history.replaceState(null, '', url);
      }
    }

    chips.forEach(function (c) {
      c.addEventListener('click', function () {
        state.cat = c.getAttribute('data-filter') || 'All';
        apply();
      });
    });

    input.addEventListener('input', function () {
      state.q = input.value.trim().toLowerCase();
      apply();
    });

    clearBtn.addEventListener('click', function () {
      state = { cat: 'All', tag: '', q: '' };
      input.value = '';
      apply();
      input.focus();
    });

    // "/" focuses the search field when not already typing
    doc.addEventListener('keydown', function (e) {
      var tag = (e.target.tagName || '').toLowerCase();
      var typing = tag === 'input' || tag === 'textarea' || e.target.isContentEditable;
      if (e.key === '/' && !typing && !doc.querySelector('.cmdk.open')) {
        e.preventDefault();
        input.focus();
      }
    });

    // restore filters from the URL
    var params = new URLSearchParams(window.location.search);
    if (params.get('cat')) state.cat = params.get('cat');
    if (params.get('tag')) state.tag = params.get('tag');
    if (params.get('q')) { state.q = params.get('q').toLowerCase(); input.value = params.get('q'); }
    apply(false);
  })();
})();
