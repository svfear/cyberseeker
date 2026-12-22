/* Mobile navigation: sticky bar + full-screen panel. Self-contained. */
(function () {
  if (window.__mnavInit) return; window.__mnavInit = true;

  var LINKS = [
    ['Home', 'index.html'],
    ['Write-ups', 'writeups.html'],
    ['Administrator', 'administrator-htb-writeup.html'],
    ['Intent', 'intent-attack-surface-writeup.html'],
    ['SmartHire', 'smarthire-htb-writeup.html'],
    ['Variatype', 'variatype-htb-writeup.html'],
    ['Cat', 'cat-htb-writeup.html'],
    ['Methodology', 'web-pen-methedology.html'],
    ['Capabilities', 'index.html#capabilities'],
    ['Experience', 'index.html#experience'],
    ['Credentials', 'index.html#credentials'],
    ['CV', 'resume.pdf']
  ];
  var EXT = [
    ['HTB profile', 'https://profile.hackthebox.com/profile/019c50c2-1b66-726c-9c02-517ea6343702'],
    ['GitHub', 'https://github.com/svfear'],
    ['LinkedIn', 'https://www.linkedin.com/in/ahmed-mahmoud-svfear4036742bb/'],
    ['TrazTech credential', 'https://associate.traztech.ca/verify/TT-ASSOC-2026-0051']
  ];

  function el(tag, cls, txt) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (txt) n.textContent = txt;
    return n;
  }

  function build() {
    if (document.querySelector('.mbar')) return;

    var bar = el('div', 'mbar');
    var mark = el('a', 'mbar-mark', 'SVFEAR');
    mark.href = 'index.html';
    var btn = el('button', 'mbar-btn');
    btn.type = 'button';
    btn.setAttribute('aria-label', 'Open menu');
    btn.setAttribute('aria-expanded', 'false');
    btn.setAttribute('aria-controls', 'mnav');
    btn.innerHTML = '<span></span><span></span><span></span>';

    var panel = el('div', 'mnav');
    panel.id = 'mnav';
    panel.setAttribute('role', 'dialog');
    panel.setAttribute('aria-modal', 'true');
    panel.setAttribute('aria-label', 'Site menu');
    var inner = el('div', 'mnav-in');
    inner.appendChild(el('p', 'mnav-h', 'Navigate'));

    LINKS.forEach(function (l) {
      var a = el('a', 'mnav-l', l[0]);
      a.href = l[1];
      inner.appendChild(a);
    });

    inner.appendChild(el('p', 'mnav-h', 'Elsewhere'));
    EXT.forEach(function (l) {
      var a = el('a', 'mnav-l mnav-x', l[0]);
      a.href = l[1];
      a.target = '_blank';
      a.rel = 'noopener noreferrer';
      inner.appendChild(a);
    });

    panel.appendChild(inner);
    bar.appendChild(mark);
    bar.appendChild(btn);
    document.body.insertBefore(panel, document.body.firstChild);
    document.body.insertBefore(bar, document.body.firstChild);

    var open = false;
    function setOpen(v) {
      open = v;
      document.documentElement.classList.toggle('mnav-open', v);
      document.body.classList.toggle('mnav-open', v);
      btn.setAttribute('aria-expanded', v ? 'true' : 'false');
      btn.setAttribute('aria-label', v ? 'Close menu' : 'Open menu');
      panel.setAttribute('data-open', v ? '1' : '0');
    }
    btn.addEventListener('click', function (e) { e.stopPropagation(); setOpen(!open); });
    panel.addEventListener('click', function (e) {
      if (e.target === panel) setOpen(false);
      if (e.target.closest('a')) setOpen(false);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && open) setOpen(false);
    });
    setOpen(false);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', build);
  } else { build(); }
})();
