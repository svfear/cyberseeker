/* Svfear portfolio, preview build (v2) — navigation and page behaviour. */
(function () {
  'use strict';
  var doc = document;

  /* ---------- site index: one list, used by the command palette ---------- */
  var SITE = [
    { g: 'Pages', t: 'Home', h: 'index.html', k: 'page', kw: 'home start main' },
    { g: 'Pages', t: 'Write-ups index', h: 'writeups.html', k: 'page', kw: 'all writeups list filter index' },
    { g: 'Pages', t: 'CV (PDF)', h: 'resume.pdf', k: 'pdf', kw: 'resume curriculum vitae cv' },
    { g: 'Pages', t: 'Contact', h: 'index.html#contact', k: 'page', kw: 'contact email hire work' },
    { g: 'Selected work', t: 'NetProbe: async port scanner', h: 'netprobe.html', k: 'tool', kw: 'netprobe scanner python port scanner async pypi nmap benchmark tool' },

    { g: 'Selected work', t: 'Intent Attack Surface: seventeen Android labs', h: 'intent-attack-surface-writeup.html', k: 'research', kw: 'android intent exported component pendingintent deep link jadx adb hextree mobile' },
    { g: 'Selected work', t: 'NetProbe: async port scanner on PyPI', h: 'https://pypi.org/project/netprobe-scanner/', k: 'tool', kw: 'python scanner port scan service fingerprint tcp udp tool pypi' },
    { g: 'Selected work', t: 'NetProbe benchmark: NetProbe against nmap', h: 'https://github.com/svfear/NetProbe/blob/main/docs/BENCHMARK.md', k: 'doc', kw: 'benchmark nmap timings comparison scanme results' },

    { g: 'Write-ups', t: 'Intent Attack Surface: Seventeen Android Labs', h: 'intent-attack-surface-writeup.html', k: 'hextree', kw: 'android intent exported component pendingintent deep link jadx adb hextree mobile' },
    { g: 'Write-ups', t: 'Hextree: hidden activities, an API key and a JNI library', h: 'hextree-android-reverse-engineering.html', k: 'hextree', kw: 'android reversing jadx jni apk diffing api key adb hidden activity mobile' },
    { g: 'Write-ups', t: 'Administrator: ACL abuse to DCSync (HTB, Windows, Medium)', h: 'administrator-htb-writeup.html', k: 'htb', kw: 'active directory kerberos kerberoast dcsync bloodhound windows acl genericall genericwrite password safe' },
    { g: 'Write-ups', t: 'SmartHire: subdomain discovery to root (HTB, Linux, Medium)', h: 'smarthire-htb-writeup.html', k: 'htb', kw: 'mlflow pickle deserialization cve-2024-37054 subdomain vhost sudo privesc web linux' },
    { g: 'Write-ups', t: 'Variatype: exposed Git to root (HTB, Linux, Medium)', h: 'variatype-htb-writeup.html', k: 'htb', kw: 'git history designspace file write zip filename sudo privesc web linux' },
    { g: 'Write-ups', t: 'Cat: exposed source to root (HTB, Linux, Medium)', h: 'cat-htb-writeup.html', k: 'htb', kw: 'git sql injection sqlite xss gitea stored xss logs privesc web linux' },
    { g: 'Write-ups', t: 'Eureka: foothold to root (HTB, Linux, Hard)', h: 'eureka-htb-writeup.html', k: 'htb', kw: 'spring boot actuator heapdump eureka registry poisoning cron log injection privesc linux hard' },
    { g: 'Write-ups', t: 'Footprinting Lab, Hard: SNMP to database (HTB Academy)', h: 'htb-footprinting-lab-hard.html', k: 'academy', kw: 'snmp community string onesixtyone imap ssh mysql database recon academy' },
    { g: 'Write-ups', t: 'Footprinting Lab, Medium: NFS share to database (HTB Academy)', h: 'htb-footprinting-lab-medium.html', k: 'academy', kw: 'nfs smb rdp xfreerdp mssql database recon academy' },
    { g: 'Write-ups', t: 'Information Gathering, Web Edition (HTB Academy)', h: 'information-gathering-web-skill-assessment.html', k: 'academy', kw: 'whois whatweb vhost gobuster robots reconspider crawling api key recon' },
    { g: 'Write-ups', t: 'CowBoyHacker (TryHackMe)', h: 'cowboyhacker.html', k: 'thm', kw: 'ftp anonymous hydra ssh tar gtfobins thm easy' },
    { g: 'Write-ups', t: 'FowSniff (TryHackMe)', h: 'fowsniff.html', k: 'thm', kw: 'osint github leak pop3 ssh privesc thm easy' },
    { g: 'Write-ups', t: 'Web penetration testing methodology', h: 'web-pen-methedology.html', k: 'notes', kw: 'methodology recon subfinder nuclei arjun sqlmap wordpress workflow' },
    { g: 'Write-ups', t: 'Learning cybersecurity: a getting started guide', h: 'learn-cybersec.html', k: 'notes', kw: 'beginner guide learning career start' },

    { g: 'Elsewhere', t: 'TrazTech credential: TT-ASSOC-2026-0051 (verify)', h: 'https://associate.traztech.ca/verify/TT-ASSOC-2026-0051', k: 'verify', kw: 'traztech credential verify associate contractor' },
    { g: 'Elsewhere', t: 'Hack The Box profile', h: 'https://profile.hackthebox.com/profile/019c50c2-1b66-726c-9c02-517ea6343702', k: 'htb', kw: 'hackthebox htb profile machines rank master level' },
    { g: 'Elsewhere', t: 'GitHub: svfear', h: 'https://github.com/svfear', k: 'code', kw: 'github code repos source' },
    { g: 'Elsewhere', t: 'PyPI: netprobe-scanner', h: 'https://pypi.org/project/netprobe-scanner/', k: 'code', kw: 'pypi package netprobe scanner install' },
    { g: 'Elsewhere', t: 'LinkedIn', h: 'https://www.linkedin.com/in/ahmed-mahmoud-svfear4036742bb/', k: 'profile', kw: 'linkedin profile work history' },
    { g: 'Elsewhere', t: 'Email: ahmedmahmou5577@gmail.com', h: 'mailto:ahmedmahmou5577@gmail.com', k: 'mail', kw: 'email mail contact gmail' }
  ];

  /* ---------- command palette ---------- */
  var ov, box, input, list, items = [], sel = 0;

  function build() {
    ov = doc.createElement('div');
    ov.className = 'cmdk-ov';
    ov.setAttribute('aria-hidden', 'true');
    box = doc.createElement('div');
    box.className = 'cmdk';
    box.setAttribute('role', 'dialog');
    box.setAttribute('aria-modal', 'true');
    box.setAttribute('aria-label', 'Jump to a page, write-up or link');
    box.innerHTML =
      '<div class="cmdk-in"><span aria-hidden="true">&#9906;</span>' +
      '<input id="cmdk-input" type="text" role="combobox" aria-expanded="true" aria-controls="cmdk-list" aria-autocomplete="list" placeholder="Jump to a write-up, project or link" autocomplete="off" spellcheck="false">' +
      '<kbd class="kbtn" style="border:0;padding:0;background:none">esc</kbd></div>' +
      '<div class="cmdk-list" id="cmdk-list" role="listbox" aria-label="Results"></div>' +
      '<div class="cmdk-f"><span><kbd>&#8593;</kbd><kbd>&#8595;</kbd> move</span><span><kbd>enter</kbd> open</span><span><kbd>&#8984;</kbd><kbd>K</kbd> toggle</span></div>';
    doc.body.appendChild(ov);
    doc.body.appendChild(box);
    input = doc.getElementById('cmdk-input');
    list = doc.getElementById('cmdk-list');
    input.addEventListener('input', function () { render(input.value); });
    input.addEventListener('keydown', onKey);
    ov.addEventListener('click', close);
    box.addEventListener('keydown', onKey);
  }

  function score(text, q) {
    text = text.toLowerCase();
    if (!q) return 1;
    var i = text.indexOf(q);
    if (i > -1) return 100 - i;
    var t = 0, j = 0;
    for (var k = 0; k < text.length && j < q.length; k++) {
      if (text[k] === q[j]) { j++; t += k / 10; }
    }
    return j === q.length ? 10 - t : -1;
  }

  function render(q) {
    q = (q || '').trim().toLowerCase();
    var hits = SITE.map(function (it) {
      var s = score(it.t, q);
      var kw = score(it.kw || '', q);
      if (kw > 0) s = Math.max(s, kw * 0.8);
      var g = score(it.g, q);
      if (g > 0) s = Math.max(s, g * 0.25);
      return s < 0 ? null : { it: it, s: s };
    }).filter(Boolean).sort(function (a, b) { return b.s - a.s; }).slice(0, 30);

    items = hits; sel = 0;
    if (!hits.length) {
      list.innerHTML = '<div class="cmdk-e">No match for "' + esc(q) + '".</div>';
      return;
    }
    var html = '', last = '';
    hits.forEach(function (h, i) {
      if (h.it.g !== last) { html += '<div class="cmdk-g">' + h.it.g + '</div>'; last = h.it.g; }
      html += '<div class="cmdk-i" role="option" id="cmdk-i-' + i + '" aria-selected="' + (i === 0) + '" data-h="' + esc(h.it.h) + '">' +
        '<span>' + mark(h.it.t, q) + '</span><span class="k">' + h.it.k + '</span></div>';
    });
    list.innerHTML = html;
    list.querySelectorAll('.cmdk-i').forEach(function (el) {
      el.addEventListener('mouseenter', function () { setSel(+el.id.split('-').pop()); });
      el.addEventListener('click', function () { go(el.getAttribute('data-h')); });
    });
    list.setAttribute('aria-activedescendant', 'cmdk-i-0');
  }

  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]; }); }
  function mark(t, q) {
    if (!q) return esc(t);
    var i = t.toLowerCase().indexOf(q);
    if (i < 0) return esc(t);
    return esc(t.slice(0, i)) + '<mark>' + esc(t.slice(i, i + q.length)) + '</mark>' + esc(t.slice(i + q.length));
  }

  function setSel(n) {
    var all = list.querySelectorAll('.cmdk-i');
    if (!all.length) return;
    sel = (n + all.length) % all.length;
    all.forEach(function (el, i) { el.setAttribute('aria-selected', String(i === sel)); });
    list.setAttribute('aria-activedescendant', 'cmdk-i-' + sel);
    var el = all[sel];
    if (el && el.scrollIntoView) el.scrollIntoView({ block: 'nearest' });
  }

  function onKey(e) {
    if (e.key === 'ArrowDown') { e.preventDefault(); setSel(sel + 1); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); setSel(sel - 1); }
    else if (e.key === 'Enter') { e.preventDefault(); var it = items[sel]; if (it) go(it.it.h); }
    else if (e.key === 'Escape') { e.preventDefault(); close(); }
  }

  function go(h) {
    close();
    if (!h) return;
    if (h.charAt(0) === '#') { location.hash = h; return; }
    location.href = h;
  }

  function open() {
    if (!box) build();
    ov.classList.add('open'); box.classList.add('open');
    ov.setAttribute('aria-hidden', 'false');
    render(''); input.value = ''; input.focus();
    doc.documentElement.style.overflow = 'hidden';
  }
  function close() {
    if (!box) return;
    ov.classList.remove('open'); box.classList.remove('open');
    ov.setAttribute('aria-hidden', 'true');
    doc.documentElement.style.overflow = '';
  }
  function toggle() { box && box.classList.contains('open') ? close() : open(); }

  doc.addEventListener('keydown', function (e) {
    var tag = (e.target.tagName || '').toLowerCase();
    var typing = tag === 'input' || tag === 'textarea' || e.target.isContentEditable;
    if ((e.metaKey || e.ctrlKey) && (e.key === 'k' || e.key === 'K')) { e.preventDefault(); toggle(); return; }
    if (e.key === '/' && !typing) {
      var q = doc.getElementById('q');
      if (q) { e.preventDefault(); q.focus(); return; }
      if (!box || !box.classList.contains('open')) { e.preventDefault(); open(); }
    }
    if (e.key === 'Escape' && box && box.classList.contains('open')) close();
  });

  doc.querySelectorAll('[data-cmdk]').forEach(function (b) {
    b.addEventListener('click', function (e) { e.preventDefault(); open(); });
  });

  /* ---------- write-ups index: search, platform and technique filters ---------- */
  (function index() {
    var listEl = doc.getElementById('idx');
    if (!listEl) return;
    var rows = [].slice.call(listEl.querySelectorAll('.ent'));
    var q = doc.getElementById('q');
    var chips = [].slice.call(doc.querySelectorAll('.chip[data-f],.chip[data-p]'));
    var countEl = doc.getElementById('count');
    var empty = doc.getElementById('empty');
    var clear = doc.getElementById('clear');
    var state = { q: '', p: 'All', f: 'All' };

    var tags = {};
    rows.forEach(function (r) {
      (r.getAttribute('data-tags') || '').split(',').forEach(function (t) {
        t = t.trim(); if (t) tags[t] = (tags[t] || 0) + 1;
      });
    });

    function apply() {
      var n = 0;
      rows.forEach(function (r) {
        var text = (r.getAttribute('data-text') || r.textContent).toLowerCase();
        var platOk = state.p === 'All' || (r.getAttribute('data-platform') || '') === state.p;
        var tagsOk = state.f === 'All' || (r.getAttribute('data-tags') || '').indexOf(state.f) > -1;
        var qOk = !state.q || text.indexOf(state.q) > -1;
        var show = platOk && tagsOk && qOk;
        r.hidden = !show;
        if (show) n++;
      });
      if (countEl) countEl.textContent = (n === rows.length ? rows.length : n + ' of ' + rows.length) + (rows.length === 1 ? ' entry' : ' entries');
      if (empty) empty.hidden = n !== 0;
      if (clear) clear.hidden = !(state.q || state.f !== 'All' || state.p !== 'All');
      chips.forEach(function (c) {
        var isPlat = c.getAttribute('data-g') === 'p';
        var v = c.getAttribute(isPlat ? 'data-p' : 'data-f') || 'All';
        c.setAttribute('aria-pressed', String(v === (isPlat ? state.p : state.f)));
      });
      if (history.replaceState) {
        var p = [];
        if (state.p !== 'All') p.push('p=' + encodeURIComponent(state.p));
        if (state.f !== 'All') p.push('f=' + encodeURIComponent(state.f));
        if (state.q) p.push('q=' + encodeURIComponent(state.q));
        history.replaceState(null, '', location.pathname + (p.length ? '?' + p.join('&') : ''));
      }
    }

    if (q) q.addEventListener('input', function () { state.q = q.value.trim().toLowerCase(); apply(); });
    chips.forEach(function (c) {
      c.addEventListener('click', function () {
        if (c.getAttribute('data-g') === 'p') state.p = c.getAttribute('data-p') || 'All';
        else state.f = c.getAttribute('data-f') || 'All';
        apply();
      });
    });
    if (clear) clear.addEventListener('click', function () {
      state = { q: '', p: 'All', f: 'All' }; if (q) q.value = ''; apply(); if (q) q.focus();
    });

    var p = new URLSearchParams(location.search);
    if (p.get('p')) state.p = p.get('p');
    if (p.get('f')) state.f = p.get('f');
    if (p.get('q')) { state.q = p.get('q').toLowerCase(); if (q) q.value = p.get('q'); }
    apply();
  })();

  /* ---------- article: contents rail, scroll spy, progress ---------- */
  (function article() {
    var body = doc.querySelector('.art-body');
    var toc = doc.getElementById('toc');
    if (body && toc) {
      var hs = [].slice.call(body.querySelectorAll('h2'));
      hs.forEach(function (h, i) {
        if (!h.id) h.id = 's' + (i + 1);
      });
      toc.innerHTML = '<p class="toc-k">Contents</p><ol>' + hs.map(function (h) {
        return '<li><a href="#' + h.id + '">' + h.textContent.replace(/^\s+|\s+$/g, '') + '</a></li>';
      }).join('') + '</ol><div class="prog"><i></i></div>';
      var links = [].slice.call(toc.querySelectorAll('a'));
      var bar = toc.querySelector('.prog i');
      var spy = function () {
        var top = window.scrollY + 140, cur = 0;
        hs.forEach(function (h, i) { if (h.getBoundingClientRect().top + window.scrollY <= top) cur = i; });
        links.forEach(function (a, i) { a.classList.toggle('on', i === cur); });
        var end = body.getBoundingClientRect().bottom + window.scrollY;
        var pct = Math.min(1, Math.max(0, (top - body.offsetTop) / Math.max(1, end - body.offsetTop)));
        if (bar) bar.style.width = (pct * 100).toFixed(1) + '%';
      };
      window.addEventListener('scroll', spy, { passive: true });
      window.addEventListener('resize', spy);
      spy();
    }

    var pb = doc.querySelector('.pbar');
    var up = doc.querySelector('.up');
    if (pb || up) {
      var onScroll = function () {
        var h = doc.documentElement.scrollHeight - window.innerHeight;
        if (pb) pb.style.width = (h > 0 ? (window.scrollY / h) * 100 : 0) + '%';
        if (up) up.classList.toggle('on', window.scrollY > 900);
      };
      window.addEventListener('scroll', onScroll, { passive: true });
      onScroll();
    }
    if (up) up.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });

    /* ---------- phone menu ---------- */
    var bar = doc.querySelector('.bar');
    var pnav = doc.querySelector('.bar-nav');
    var kbtn = bar && bar.querySelector('[data-cmdk]');
    if (bar && pnav && kbtn) {
      var here = location.pathname.split('/').pop() || 'index.html';
      var article = !!doc.querySelector('.art-top');
      var mk = function (a) {
        var href = a.getAttribute('href') || '';
        var target = href.split('#')[0].split('/').pop();
        var cur = '';
        if (target && target === here) cur = 'page';
        else if (article && target === 'writeups.html') cur = 'true';
        return '<a href="' + href + '"' + (cur ? ' aria-current="' + cur + '"' : '') + '>' + a.textContent + '</a>';
      };
      var btn = doc.createElement('button');
      btn.className = 'mbtn';
      btn.type = 'button';
      btn.setAttribute('aria-expanded', 'false');
      btn.setAttribute('aria-controls', 'mnav');
      btn.setAttribute('aria-label', 'Open menu');
      btn.textContent = 'Menu';
      var panel = doc.createElement('div');
      panel.className = 'mnav';
      panel.id = 'mnav';
      panel.hidden = true;
      panel.innerHTML = '<nav aria-label="Primary, phone">' + [].slice.call(pnav.querySelectorAll('a')).map(mk).join('') + '</nav>';
      kbtn.parentNode.insertBefore(btn, kbtn);
      bar.appendChild(panel);
      var first = function () { return panel.querySelector('a'); };
      var openM = function () {
        panel.hidden = false;
        btn.setAttribute('aria-expanded', 'true');
        var f = first(); if (f) f.focus();
      };
      var closeM = function (back) {
        if (panel.hidden) return;
        panel.hidden = true;
        btn.setAttribute('aria-expanded', 'false');
        if (back) btn.focus();
      };
      btn.addEventListener('click', function () { panel.hidden ? openM() : closeM(true); });
      panel.addEventListener('click', function (e) {
        var a = e.target.closest ? e.target.closest('a') : null;
        if (a) closeM(false);
      });
      doc.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' || e.key === 'Esc') closeM(true);
      });
      doc.addEventListener('click', function (e) {
        if (!panel.hidden && !bar.contains(e.target)) closeM(false);
      });
      window.addEventListener('resize', function () {
        if (window.innerWidth > 820) closeM(false);
      });
    }
  })();
})();

/* load mobile navigation on every page that includes v2.js */
(function () {
  if (document.querySelector('script[src*="mnav.js"]')) return;
  var s = document.createElement('script');
  s.src = 'mnav.js'; s.defer = true;
  document.head.appendChild(s);
})();
