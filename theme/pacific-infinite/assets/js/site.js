(function () {
  var nav = document.getElementById('pit-nav');
  var burger = document.querySelector('.pit-burger');
  if (nav && burger) {
    burger.addEventListener('click', function () {
      burger.setAttribute('aria-expanded', nav.classList.toggle('open'));
    });
    nav.querySelectorAll('.menu-item-has-children').forEach(function (li) {
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'pit-sub-toggle';
      btn.textContent = '▼';
      btn.setAttribute('aria-expanded', 'false');
      btn.setAttribute('aria-label', 'Show ' + li.querySelector('a').textContent + ' submenu');
      li.insertBefore(btn, li.querySelector('.sub-menu'));
      btn.addEventListener('click', function () {
        var open = li.classList.toggle('open');
        li.classList.toggle('closed', !open);
        btn.setAttribute('aria-expanded', open);
      });
      li.addEventListener('mouseleave', function () { li.classList.remove('closed'); });
    });
    document.addEventListener('keydown', function (e) {
      if (e.key !== 'Escape') return;
      nav.querySelectorAll('.menu-item-has-children').forEach(function (li) {
        li.classList.remove('open');
        li.classList.add('closed');
      });
      if (nav.classList.contains('open')) {
        nav.classList.remove('open');
        burger.setAttribute('aria-expanded', 'false');
        burger.focus();
      }
    });
  }

  var top = document.querySelector('.pit-top');
  if (top) {
    window.addEventListener('scroll', function () { top.hidden = window.scrollY < 600; }, { passive: true });
    top.addEventListener('click', function () { window.scrollTo({ top: 0 }); });
  }

  var filters = document.querySelector('.pit-filters');
  if (filters) {
    filters.addEventListener('click', function (e) {
      var button = e.target.closest('button');
      if (!button) return;
      filters.querySelectorAll('button').forEach(function (b) { b.setAttribute('aria-pressed', b === button); });
      var key = button.getAttribute('data-filter') || button.textContent.trim();
      var shown = 0;
      var cards = document.querySelectorAll('[data-sectors]');
      cards.forEach(function (card) {
        var show = key === 'all' || key === 'All' || card.getAttribute('data-sectors').split(' ').indexOf(key) > -1;
        card.style.display = show ? '' : 'none';
        if (show) shown++;
      });
      var none = document.querySelector('.pit-none');
      if (none) none.hidden = shown > 0;
    });
  }
})();
