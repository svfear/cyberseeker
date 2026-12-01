/* ============================================================
   Svfear portfolio — interaction layer
   Command palette, scroll progress, section spy, reveal,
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
     Scroll progress + back to top
     --------------------------------------------------------- */
  var progress = doc.createElement('div');
  progress.className = 'scroll-progress';
  progress.setAttribute('aria-hidden', 'true');
  doc.body.appendChild(progress);

  var toTop = doc.createElement('button');
  toTop.type = 'button';
  toTop.className = 'to-top';
  toTop.setAttribute('aria-label', 'Back to top');
  toTop.innerHTML = '<span aria-hidden="true">&uarr;</span>';
  doc.body.appendChild(toTop);
  toTop.addEventListener('click', function () {
    window.scrollTo({ top: 0, behavior: reduced ? 'auto' : 'smooth' });
  });

  var ticking = false;
  function onScroll() {
    if (ticking) return;
    ticking = true;
    window.requestAnimationFrame(function () {
      var max = doc.documentElement.scrollHeight - window.innerHeight;
      var ratio = max > 0 ? window.scrollY / max : 0;
      progress.style.transform = 'scaleX(' + Math.min(1, Math.max(0, ratio)) + ')';
      toTop.classList.toggle('show', window.scrollY > window.innerHeight * 0.9);
      ticking = false;
    });
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll, { passive: true });
  onScroll();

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
     Command palette
     --------------------------------------------------------- */
  (function palette() {
    var index = [];

    function scrollToEl(el) {
      var navH = $('nav') ? $('nav').offsetHeight : 64;
      var top = el.getBoundingClientRect().top + window.scrollY - navH - 12;
      window.scrollTo({ top: top, behavior: reduced ? 'auto' : 'smooth' });
    }

    function slug(text) {
      return text.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40);
    }

    function build() {
      var seen = {};
      function add(label, kind, run, keywords) {
        label = (label || '').replace(/\s+/g, ' ').trim();
        if (!label) return;
        var key = label.toLowerCase() + '|' + kind;
        if (seen[key]) return;
        seen[key] = true;
        index.push({ label: label, kind: kind, run: run, keywords: (keywords || '').toLowerCase() });
      }

      // in-page sections
      $$('.nav-links a[href^="#"]').forEach(function (a) {
        var id = a.getAttribute('href').slice(1);
        var el = doc.getElementById(id);
        if (!el) return;
        add(a.textContent, 'Section', function () { scrollToEl(el); });
      });

      // projects
      $$('.project-card').forEach(function (card) {
        var t = $('.project-title', card);
        if (!t) return;
        add(t.textContent, 'Project', function () { scrollToEl(card); });
      });

      // write-ups
      $$('.wu-card').forEach(function (a) {
        var t = $('.wu-title', a);
        var c = $('.wu-cat', a);
        if (!t) return;
        var href = a.getAttribute('href');
        var tags = $$('.wu-tag', a).map(function (x) { return x.textContent; }).join(' ');
        add(t.textContent, 'Write-up', function () { window.location.href = href; }, tags + ' ' + (c ? c.textContent : ''));
      });

      // article headings
      $$('article h2, main h2, .card h2, section h2').forEach(function (h) {
        if (!h.textContent.trim()) return;
        if (!h.id) h.id = slug(h.textContent);
        var el = h;
        add(h.textContent, 'Section', function () { scrollToEl(el); });
      });

      // outbound links
      $$('.contact-link, .foot-col a, .hero-btns a, .site-bar-links a').forEach(function (a) {
        var label = a.textContent.replace(/\s+/g, ' ').trim();
        var href = a.getAttribute('href') || '';
        if (!label || !href || href.charAt(0) === '#') return;
        var kind = /^https?:/i.test(href) ? 'Link' : 'Page';
        add(label, kind, function () { window.open(href, a.target === '_blank' ? '_blank' : '_self', 'noopener'); }, href);
      });

      // commands
      var email = 'ahmedmahmou5577@gmail.com';
      add('Copy email address', 'Command', function () { copyText(email, 'Email copied'); }, 'mail contact copy');
      add('Download CV', 'Command', function () { window.open('resume.pdf', '_blank', 'noopener'); }, 'resume pdf hire');
    }

    build();
    if (!index.length) return;

    // trigger button
    var trigger = $('.cmd-trigger');
    if (!trigger) {
      trigger = doc.createElement('button');
      trigger.type = 'button';
      trigger.className = 'cmd-trigger';
      trigger.setAttribute('aria-label', 'Search this site');
      trigger.innerHTML = '<span aria-hidden="true">&#9906;</span><span>Search</span><span class="cmd-trigger-key">Ctrl K</span>';
      var navList = $('.nav-links');
      if (navList) {
        var li = doc.createElement('li');
        li.className = 'nav-cmd';
        li.appendChild(trigger);
        navList.appendChild(li);
      } else if ($('.site-bar-links')) {
        $('.site-bar-links').appendChild(trigger);
      }
    }

    // markup
    var overlay = doc.createElement('div');
    overlay.className = 'cmdk-overlay';
    overlay.setAttribute('aria-hidden', 'true');

    var panel = doc.createElement('div');
    panel.className = 'cmdk';
    panel.setAttribute('role', 'dialog');
    panel.setAttribute('aria-modal', 'true');
    panel.setAttribute('aria-label', 'Search this site');
    panel.innerHTML =
      '<input class="cmdk-input" type="text" role="combobox" aria-expanded="true" aria-controls="cmdk-list" ' +
      'aria-autocomplete="list" autocomplete="off" spellcheck="false" placeholder="Search sections, write-ups, projects, links" ' +
      'aria-label="Search this site">' +
      '<ul class="cmdk-list" id="cmdk-list" role="listbox" aria-label="Results"></ul>' +
      '<div class="cmdk-foot">' +
      '<span><kbd>&uarr;</kbd><kbd>&darr;</kbd>move</span>' +
      '<span><kbd>Enter</kbd>open</span>' +
      '<span><kbd>Esc</kbd>close</span>' +
      '<span><kbd>/</kbd>opens search</span>' +
      '</div>';

    doc.body.appendChild(overlay);
    doc.body.appendChild(panel);

    var input = $('.cmdk-input', panel);
    var list = $('.cmdk-list', panel);
    var visible = [];
    var selected = 0;

    function score(q, item) {
      if (!q) return 1;
      var label = item.label.toLowerCase();
      var hay = label + ' ' + item.kind.toLowerCase() + ' ' + item.keywords;
      var i = hay.indexOf(q);
      if (i === 0) return 1000;
      if (i > 0) return 600 - i;
      // subsequence match
      var j = 0, gaps = 0, last = -1;
      for (var k = 0; k < label.length && j < q.length; k++) {
        if (label.charAt(k) === q.charAt(j)) {
          if (last >= 0) gaps += k - last - 1;
          last = k;
          j++;
        }
      }
      return j === q.length ? 300 - gaps : -1;
    }

    function render(q) {
      var query = (q || '').trim().toLowerCase();
      var results = [];
      index.forEach(function (item) {
        var s = score(query, item);
        if (s >= 0) results.push({ item: item, score: s });
      });
      results.sort(function (a, b) { return b.score - a.score; });

      var order = ['Command', 'Section', 'Project', 'Write-up', 'Page', 'Link'];
      var buckets = {};
      results.forEach(function (r) {
        (buckets[r.item.kind] = buckets[r.item.kind] || []).push(r.item);
      });

      list.innerHTML = '';
      visible = [];
      order.forEach(function (kind) {
        var bucket = buckets[kind];
        if (!bucket) return;
        var head = doc.createElement('li');
        head.className = 'cmdk-group';
        head.textContent = kind;
        list.appendChild(head);
        bucket.slice(0, 6).forEach(function (item) {
          var li = doc.createElement('li');
          li.className = 'cmdk-item';
          li.setAttribute('role', 'option');
          li.id = 'cmdk-opt-' + visible.length;
          li.innerHTML = '<span class="cmdk-item-label"></span><span class="cmdk-item-kind"></span>';
          $('.cmdk-item-label', li).textContent = item.label;
          $('.cmdk-item-kind', li).textContent = item.kind;
          li.addEventListener('click', function () { run(item); });
          li.addEventListener('mousemove', function () { select(visible.indexOf(item)); });
          list.appendChild(li);
          visible.push(item);
        });
      });

      if (!visible.length) {
        var empty = doc.createElement('li');
        empty.className = 'cmdk-empty';
        empty.textContent = 'Nothing matches "' + q + '"';
        list.appendChild(empty);
        input.removeAttribute('aria-activedescendant');
      } else {
        select(0);
      }
    }

    function select(i) {
      if (!visible.length) return;
      selected = (i + visible.length) % visible.length;
      var options = $$('.cmdk-item', list);
      options.forEach(function (el, idx) {
        var on = idx === selected;
        el.setAttribute('aria-selected', on ? 'true' : 'false');
        if (on) {
          input.setAttribute('aria-activedescendant', el.id);
          var top = el.offsetTop;
          var bottom = top + el.offsetHeight;
          if (top < list.scrollTop) list.scrollTop = top - 8;
          else if (bottom > list.scrollTop + list.clientHeight) list.scrollTop = bottom - list.clientHeight + 8;
        }
      });
    }

    function open() {
      overlay.classList.add('open');
      panel.classList.add('open');
      overlay.setAttribute('aria-hidden', 'false');
      doc.body.style.overflow = 'hidden';
      input.value = '';
      render('');
      window.requestAnimationFrame(function () { input.focus(); });
    }

    function close(restore) {
      overlay.classList.remove('open');
      panel.classList.remove('open');
      overlay.setAttribute('aria-hidden', 'true');
      doc.body.style.overflow = '';
      if (restore !== false && trigger) trigger.focus();
    }

    function run(item) {
      close(false);
      window.setTimeout(function () { item.run(); }, 60);
    }

    if (trigger) trigger.addEventListener('click', open);
    overlay.addEventListener('click', function () { close(); });

    input.addEventListener('input', function () { render(input.value); });

    panel.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown') { e.preventDefault(); select(selected + 1); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); select(selected - 1); }
      else if (e.key === 'Home') { e.preventDefault(); select(0); }
      else if (e.key === 'End') { e.preventDefault(); select(visible.length - 1); }
      else if (e.key === 'Enter') {
        e.preventDefault();
        if (visible[selected]) run(visible[selected]);
      } else if (e.key === 'Escape') {
        e.preventDefault();
        close();
      }
    });

    doc.addEventListener('keydown', function (e) {
      var tag = (e.target.tagName || '').toLowerCase();
      var typing = tag === 'input' || tag === 'textarea' || e.target.isContentEditable;
      if ((e.metaKey || e.ctrlKey) && (e.key === 'k' || e.key === 'K')) {
        e.preventDefault();
        if (panel.classList.contains('open')) close(); else open();
        return;
      }
      if (e.key === '/' && !typing && !panel.classList.contains('open')) {
        e.preventDefault();
        open();
        return;
      }
      if (e.key === 'Escape' && panel.classList.contains('open')) close();
    });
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
