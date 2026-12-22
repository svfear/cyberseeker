/* Mobile nav: Escape, outside tap and scroll lock. Markup and open state are CSS. */
(function () {
  var t = document.getElementById('mnav-t');
  if (!t) return;
  var panel = document.getElementById('mnav');
  var bar = document.querySelector('.mbar');
  function sync() { document.body.classList.toggle('mnav-lock', t.checked); }
  t.addEventListener('change', sync);
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && t.checked) { t.checked = false; sync(); }
  });
  document.addEventListener('click', function (e) {
    if (!t.checked) return;
    var el = e.target;
    if (panel && panel.contains(el)) return;
    if (el === t) return;
    if (bar && el.closest && el.closest('.mbar-btn')) return;
    t.checked = false; sync();
  }, true);
  sync();
})();
