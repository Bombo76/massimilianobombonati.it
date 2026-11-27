/* Massimiliano Bombonati — comportamenti della pagina (menu, video, archivio) */
(function () {
  // menu su telefono
  var b = document.querySelector('.burger'), nav = document.getElementById('nav');
  if (b && nav) {
    b.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      b.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    nav.addEventListener('click', function (ev) {
      if (ev.target.closest('a')) { nav.classList.remove('open'); b.setAttribute('aria-expanded', 'false'); }
    });
  }

  // video YouTube: si caricano (senza cookie) solo dopo il clic
  document.querySelectorAll('.vid__media[data-yt]').forEach(function (box) {
    var btn = box.querySelector('.vid__play');
    if (!btn) return;
    btn.addEventListener('click', function () {
      var id = box.getAttribute('data-yt');
      var f = document.createElement('iframe');
      f.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(id) + '?autoplay=1&rel=0';
      f.title = btn.getAttribute('aria-label') || 'Video';
      f.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture';
      f.allowFullscreen = true;
      box.innerHTML = '';
      box.appendChild(f);
    });
  });

  // puntate Spotify: il lettore si carica solo dopo il clic
  document.querySelectorAll('.vid__media[data-sp]').forEach(function (box) {
    var btn = box.querySelector('.vid__play');
    if (!btn) return;
    btn.addEventListener('click', function () {
      var f = document.createElement('iframe');
      f.src = 'https://open.spotify.com/embed/episode/' + encodeURIComponent(box.getAttribute('data-sp')) + '?theme=0';
      f.title = btn.getAttribute('aria-label') || 'Puntata';
      f.allow = 'autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture';
      f.loading = 'lazy';
      box.innerHTML = '';
      box.appendChild(f);
    });
  });

  // archivio: filtro per tema e ricerca nei titoli
  var arch = document.getElementById('arch');
  if (arch) {
    var chips = document.querySelectorAll('.chips button');
    var q = document.querySelector('.search');
    var count = document.getElementById('archCount');
    var empty = document.getElementById('archEmpty');
    var cat = (location.hash || '').replace('#', '');
    function norm(s) { return s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''); }
    function apply() {
      var t = norm(q.value.trim()), tot = 0;
      arch.querySelectorAll('.yr').forEach(function (sec) {
        var n = 0;
        sec.querySelectorAll('li').forEach(function (li) {
          var ok = (!cat || (' ' + li.dataset.cat + ' ').indexOf(' ' + cat + ' ') > -1) &&
                   (!t || norm(li.querySelector('a').textContent).indexOf(t) > -1);
          li.hidden = !ok; if (ok) n++;
        });
        sec.hidden = n === 0; tot += n;
      });
      chips.forEach(function (c) { c.setAttribute('aria-pressed', c.dataset.cat === cat ? 'true' : 'false'); });
      count.textContent = tot + (tot === 1 ? ' post' : ' post') + (cat || t ? ' trovati' : ' in archivio');
      empty.hidden = tot > 0;
    }
    chips.forEach(function (c) {
      c.addEventListener('click', function () {
        cat = c.dataset.cat;
        history.replaceState(null, '', cat ? '#' + cat : location.pathname);
        apply();
      });
    });
    q.addEventListener('input', apply);
    window.addEventListener('hashchange', function () { cat = location.hash.replace('#', ''); apply(); });
    apply();
  }
})();
