(function () {
  var KEY = 'kitex-bag-v1';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var mem = [];
  function load() { try { var v = JSON.parse(localStorage.getItem(KEY)); return Array.isArray(v) ? v : []; } catch (e) { return mem; } }
  function save(b) { mem = b; try { localStorage.setItem(KEY, JSON.stringify(b)); } catch (e) {} badge(); }
  function badge() {
    var n = load().reduce(function (t, i) { return t + i.qty; }, 0), el = $('.badge');
    el.textContent = n; el.hidden = !n; $('#bag-link').setAttribute('aria-label', 'Your bag, ' + n + (n === 1 ? ' item' : ' items'));
  }
  function rs(n) { return '₹' + n.toLocaleString('en-IN'); }
  badge();
  window.addEventListener('storage', badge);

  // Home slides: the filling bar under the photos sets the pace, so pausing it pauses the slides
  var slides = $$('.slide');
  if (slides.length) {
    var at = 0, hero = $('.hero'), box = $('.slides'), dots = $$('.dots button'), pp = $('#pause'), stopped = false, x0 = null;
    var show = function (i) {
      at = (i + slides.length) % slides.length;
      slides.forEach(function (s, k) { s.classList.toggle('on', k === at); s.inert = k !== at; dots[k].setAttribute('aria-current', k === at); });
    };
    var label = function () { hero.classList.toggle('stop', stopped); pp.setAttribute('aria-label', stopped ? 'Play slides' : 'Pause slides'); pp.innerHTML = stopped ? '<svg viewBox="0 0 24 24"><path d="M7 5l12 7-12 7z"/></svg>' : '<svg viewBox="0 0 24 24"><path d="M8 5v14M16 5v14"/></svg>'; };
    dots.forEach(function (d, k) { d.onclick = function () { show(k); }; d.addEventListener('animationend', function () { show(at + 1); }); });
    pp.onclick = function () { stopped = !stopped; label(); };
    box.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    box.addEventListener('touchend', function (e) { if (x0 === null) return; var d = e.changedTouches[0].clientX - x0; x0 = null; if (Math.abs(d) > 45) show(at + (d < 0 ? 1 : -1)); }, { passive: true });
    label();
  }

  // Search and sort on shop pages
  var grid = $('#grid'), q = $('#q'), sort = $('#sort');
  if (grid && sort) {
    var cards = $$('.card', grid), first = cards.slice(), filter = $('#filter'), opts = $$('#filter button'), only = '';
    var run = function () {
      var words = (q ? q.value : '').toLowerCase().split(/\s+/).filter(Boolean), n = 0;
      cards.forEach(function (c) { var ok = words.every(function (w) { return c.dataset.t.indexOf(w) !== -1; }) && (!only || (c.dataset.f || '').split(' ').indexOf(only) !== -1); c.hidden = !ok; if (ok) n++; });
      var l = first.slice(); if (sort.value) l.sort(function (a, b) { return (a.dataset.p - b.dataset.p) * (sort.value === 'low' ? 1 : -1); });
      l.forEach(function (c) { grid.appendChild(c); });
      $('#count').textContent = n ? n + (n === 1 ? ' product' : ' products') : 'Nothing matches. Try a shorter word, such as “lungi” or “king”.';
    };
    if (q) { q.value = new URLSearchParams(location.search).get('q') || ''; q.oninput = run; if (location.hash === '#search') q.focus(); }
    // Filter buttons (bed size, type of dhothi). The choice is kept in the address, so it stays after going back and can be shared
    if (filter) {
      var key = filter.dataset.key, want = new URLSearchParams(location.search).get(key);
      var pick = function (v) { only = v; opts.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.f === v); }); };
      opts.forEach(function (b) {
        if (b.dataset.f && b.dataset.f === want) { pick(want); filter.scrollLeft = b.offsetLeft - filter.offsetLeft - 20; }
        b.onclick = function () {
          pick(b.dataset.f); run();
          var u = new URL(location.href); if (only) u.searchParams.set(key, only); else u.searchParams.delete(key); history.replaceState(null, '', u);
        };
      });
    }
    sort.onchange = run; run();
  }

  // Product page
  var form = $('#buy');
  if (form) {
    $$('.thumbs button').forEach(function (b) { b.onclick = function () { $('.main').src = b.dataset.full; $('.main').alt = b.dataset.alt; $$('.thumbs button').forEach(function (x) { x.setAttribute('aria-current', x === b); }); }; });
    form.onsubmit = function (e) {
      e.preventDefault();
      var s = $('input[name=size]:checked', form), msg = $('.msg');
      if ($('input[name=size]', form) && !s) { msg.textContent = 'Please choose a size first.'; return; }
      var b = load(), size = s ? s.value : '', code = form.dataset.code, it = b.filter(function (x) { return x.code === code && x.size === size; })[0];
      if (it) it.qty = Math.min(it.qty + 1, 10); else b.push({ code: code, size: size, qty: 1 });
      save(b); msg.innerHTML = 'Added to your bag. <a href="/bag/">View bag</a>';
    };
  }

  // Bag page: names and prices always come from the product list, not from the saved bag
  var bag = $('#bag');
  if (bag) fetch('/static/products.json').then(function (r) { return r.json(); }).then(function (P) {
    var pin = $('#pin'), hint = $('#pin-msg'), help = hint.textContent;
    var pinVal = function () { return pin.value.replace(/\s/g, ''); }, pinOk = function () { return /^[1-9]\d{5}$/.test(pinVal()); };
    var pinMsg = function (bad) { hint.textContent = bad ? 'Please enter a 6-digit pincode, or leave it empty.' : help; hint.classList.toggle('bad', bad); pin.setAttribute('aria-invalid', bad); };
    var draw = function () {
      var b = load().filter(function (i) { return P[i.code]; }), total = 0;
      $('#lines').innerHTML = b.map(function (i, k) { var p = P[i.code]; total += p.price * i.qty;
        return '<div class="line"><a href="' + p.url + '"><img src="' + p.img + '" alt=""></a><div><a href="' + p.url + '">' + p.name + '</a>' + (i.size ? '<div class="muted size"></div>' : '') +
          '<div><span class="qty"><button data-k="' + k + '" data-d="-1" aria-label="One less">−</button><b>' + i.qty + '</b><button data-k="' + k + '" data-d="1" aria-label="One more">+</button></span><button class="rm" data-k="' + k + '" data-d="0">Remove</button></div></div><span class="price">' + rs(p.price * i.qty) + '</span></div>'; }).join('');
      var sz = $$('.size'); b.filter(function (i) { return i.size; }).forEach(function (i, k) { sz[k].textContent = 'Size: ' + i.size; });
      $('#total').textContent = rs(total);
      var text = 'Hello, I would like to order from your website:\n\n' + b.map(function (i, k) { var p = P[i.code]; return (k + 1) + '. ' + p.name + (i.size ? '\n   Size: ' + i.size : '') + '\n   Quantity: ' + i.qty + ', ' + rs(p.price * i.qty) + '\n   Code: ' + i.code; }).join('\n') +
        '\n\nTotal without delivery: ' + rs(total) + '\n\nMy name:\n' + (pinOk() ? 'Delivery pincode: ' + pinVal() + '\nDelivery address:' : 'Delivery address with pincode:');
      $('#order').href = 'https://wa.me/919188113804?text=' + encodeURIComponent(text); $('#full').hidden = !b.length; $('#empty').hidden = !!b.length;
      $$('[data-k]').forEach(function (x) { x.onclick = function () { var i = b[x.dataset.k], d = +x.dataset.d; i.qty = d ? Math.min(i.qty + d, 10) : 0; save(b.filter(function (y) { return y.qty > 0; })); draw(); }; });
    };
    pin.oninput = function () { pinMsg(false); draw(); };
    pin.onchange = function () { pinMsg(!!pinVal() && !pinOk()); };
    $('#order').onclick = function (ev) { if (pinVal() && !pinOk()) { ev.preventDefault(); pinMsg(true); pin.focus(); } };
    draw();
  }).catch(function () { $('#empty').hidden = false; $('#empty p').textContent = 'Your bag could not load. Please refresh the page.'; });
})();
