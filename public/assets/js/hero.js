// Rotating hero: arrows, dots, auto-advance (paused on hover/focus and for reduced motion).
(function () {
  var hero = document.querySelector('.hero');
  if (!hero) return;
  var slides = hero.querySelectorAll('.slide');
  var dots = hero.querySelectorAll('.dots button');
  var count = hero.querySelector('.count');
  var n = slides.length, i = 0, timer = null;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function pad(x) { return (x < 10 ? '0' : '') + x; }
  function show(k) {
    i = (k + n) % n;
    for (var j = 0; j < n; j++) {
      var on = j === i;
      slides[j].classList.toggle('on', on);
      slides[j].setAttribute('aria-hidden', on ? 'false' : 'true');
      if (dots[j]) dots[j].setAttribute('aria-current', on ? 'true' : 'false');
    }
    if (count) count.textContent = pad(i + 1) + ' / ' + pad(n);
  }
  function start() { if (!reduce && n > 1) { stop(); timer = setInterval(function () { show(i + 1); }, 7000); } }
  function stop() { if (timer) { clearInterval(timer); timer = null; } }

  var prev = hero.querySelector('[data-prev]'), next = hero.querySelector('[data-next]');
  if (prev) prev.addEventListener('click', function () { show(i - 1); start(); });
  if (next) next.addEventListener('click', function () { show(i + 1); start(); });
  dots.forEach(function (d, k) { d.addEventListener('click', function () { show(k); start(); }); });
  hero.addEventListener('mouseenter', stop);
  hero.addEventListener('mouseleave', start);
  hero.addEventListener('focusin', stop);
  hero.addEventListener('focusout', start);

  show(0);
  start();
})();
