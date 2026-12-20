/* The site's own small script. On every page: the reader's choice of appearance.
   On long articles: reading tools.
   Our own script, no external code, no tracking. Settings are kept only in the
   reader's own browser (localStorage). The page works fully without this file:
   the contents list and scripture panel then fall back to plain HTML and CSS. */
(function () {
  'use strict';
  var doc = document.documentElement;

  /* ---------- appearance: automatic, light, dark or high contrast (every page) ---------- */
  function lagret(k) { try { return localStorage.getItem('ww-' + k); } catch (e) { return null; } }
  function lagre(k, v) { try { localStorage.setItem('ww-' + k, v); } catch (e) {} }

  /* ---------- the reader's language: remembered for the next visit ---------- */
  // The site's root (layouts/alias.html) lists the languages in data-sprak and sends readers to the
  // default language. A reader who once chose another language in the language button goes there instead.
  // The choice is kept only in the reader's own browser (localStorage "ww-sprak").
  var sprakene = doc.getAttribute('data-sprak');
  if (sprakene) {
    var valgt = lagret('sprak');
    if (valgt && sprakene.split(' ').indexOf(valgt) >= 0) location.replace('./' + valgt + '/');
    return;
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[data-lang]');
    if (a) lagre('sprak', a.getAttribute('data-lang'));
  });
  function settTema(v) {
    if (v === 'lys' || v === 'mork' || v === 'kontrast') doc.setAttribute('data-tema', v);
    else doc.removeAttribute('data-tema');
    document.querySelectorAll('[data-tema-valg]').forEach(function (b) {
      b.setAttribute('aria-pressed', String(b.getAttribute('data-tema-valg') === (v || 'auto')));
    });
  }
  settTema(lagret('tema'));
  var valg = document.querySelector('.tema-valg');
  if (valg) {
    valg.hidden = false;
    valg.addEventListener('click', function (e) {
      var b = e.target.closest('[data-tema-valg]');
      if (!b) return;
      var v = b.getAttribute('data-tema-valg');
      lagre('tema', v); settTema(v);
    });
  }

  /* ---------- language button: type to find a language (every page) ---------- */
  // The list itself is plain HTML in <details> and works without this script.
  document.querySelectorAll('details.sprak').forEach(function (d) {
    var boks = d.querySelector('.sprak-sok');
    var felt = boks && boks.querySelector('input');
    if (!felt) return;
    var rader = [].slice.call(d.querySelectorAll('.sprak-alle li[data-sok]'));
    var ingen = d.querySelector('.sprak-ingen');
    // the "most used" group and both headings are hidden while searching, so each language shows once
    var fest = [].slice.call(d.querySelectorAll('.sprak-fest, .sprak-gruppe'));
    function synlige() {   // links the reader can see now, top to bottom
      return [].slice.call(d.querySelectorAll('.sprak-liste a')).filter(function (a) { return a.offsetParent !== null; });
    }
    // lower case, accents removed: "cestina" finds "Čeština"
    function enkel(t) { return t.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''); }
    rader.forEach(function (li) { li._sok = enkel(li.getAttribute('data-sok')); });
    boks.hidden = false;
    function filtrer() {
      var q = enkel(felt.value.trim());
      var treff = 0;
      rader.forEach(function (li) {
        var vis = !q || li._sok.indexOf(q) >= 0;
        li.hidden = !vis;
        if (vis) treff++;
      });
      ingen.hidden = treff > 0;
      fest.forEach(function (el) { el.hidden = !!q; });
      boks.classList.toggle('har-tekst', felt.value !== '');
    }
    felt.addEventListener('input', filtrer);
    felt.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') {              // Enter opens the first language found
        e.preventDefault();
        var a = synlige()[0];
        if (a) a.click();
      } else if (e.key === 'Escape') {
        d.open = false;
        d.querySelector('summary').focus();
      } else if (e.key === 'ArrowDown') {   // arrow keys move into the list
        e.preventDefault();
        var f = synlige()[0];
        if (f) f.focus();
      }
    });
    d.addEventListener('keydown', function (e) {
      if (e.target === felt || (e.key !== 'ArrowDown' && e.key !== 'ArrowUp' && e.key !== 'Escape')) return;
      if (e.key === 'Escape') { d.open = false; d.querySelector('summary').focus(); return; }
      var lenker = synlige();
      var i = lenker.indexOf(document.activeElement);
      if (i < 0) return;
      e.preventDefault();
      if (e.key === 'ArrowDown' && i < lenker.length - 1) lenker[i + 1].focus();
      else if (e.key === 'ArrowUp') (i > 0 ? lenker[i - 1] : felt).focus();
    });
    d.addEventListener('toggle', function () {
      if (d.open) {
        felt.value = ''; filtrer();
        // focus the search box only with a real keyboard/mouse, so phones don't pop up the keyboard at once
        if (window.matchMedia('(pointer: fine)').matches) felt.focus();
        d.querySelector('.sprak-liste').scrollTop = 0;   // start at the top, with the most used languages
      }
    });
    // a click outside closes the list
    document.addEventListener('click', function (e) { if (d.open && !d.contains(e.target)) d.open = false; });
  });

  /* ---------- reading tools: only on long articles ---------- */
  var art = document.querySelector('article.lang-artikkel');
  var bar = document.querySelector('.verktoy');
  if (!art || !bar) return;

  var side = document.querySelector('.innhold-side');
  var skrift = document.querySelector('.skrift');
  var store = {
    get: function (k) { try { return localStorage.getItem('ww-' + k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem('ww-' + k, v); } catch (e) {} }
  };
  var rem = parseFloat(getComputedStyle(doc).fontSize) || 16;
  var open = {
    innhold: store.get('innhold') !== '0',
    skrift: store.get('skrift') !== '0'
  };
  var aktiv = null; // the scripture passage shown

  doc.classList.add('js');
  bar.hidden = false;
  function btn(name) { return bar.querySelector('[data-v="' + name + '"]'); }

  /* ---------- layout: side columns when there is room, overlays when not ---------- */
  function layout() {
    var w = window.innerWidth / rem;
    var needV = 40 + 2 + 16, needH = 40 + 2 + 22;
    var dockV = open.innhold && w >= needV + (open.skrift ? 22 : 0);
    var dockH = open.skrift && w >= needH + (dockV ? 16 : 0);
    if (open.innhold && !dockV && w >= needV) dockV = true; // keep contents, scripture overlays
    doc.classList.toggle('dock-v', dockV);
    doc.classList.toggle('dock-h', dockH);
    doc.style.setProperty('--v', dockV ? '16rem' : '0rem');
    doc.style.setProperty('--h', dockH ? '22rem' : '0rem');
    btn('innhold').setAttribute('aria-pressed', String(dockV || doc.classList.contains('skuff-v')));
    btn('skrift').setAttribute('aria-pressed', String(open.skrift));
    doc.classList.toggle('vis-skrift', open.skrift);
  }

  btn('innhold').addEventListener('click', function () {
    var w = window.innerWidth / rem;
    if (w >= 58) {
      open.innhold = !open.innhold;
      store.set('innhold', open.innhold ? '1' : '0');
      doc.classList.remove('skuff-v');
    } else {
      doc.classList.toggle('skuff-v'); // drawer on small screens, not remembered
    }
    layout();
  });
  btn('skrift').addEventListener('click', function () {
    open.skrift = !open.skrift;
    store.set('skrift', open.skrift ? '1' : '0');
    layout();
  });

  // Close buttons inside the panels
  if (side) {
    var x = document.createElement('button');
    x.type = 'button'; x.className = 'panel-lukk'; x.textContent = '×';
    x.setAttribute('aria-label', bar.getAttribute('data-lukk') || 'Close');
    x.addEventListener('click', function () {
      if (doc.classList.contains('skuff-v')) { doc.classList.remove('skuff-v'); }
      else { open.innhold = false; store.set('innhold', '0'); }
      layout();
    });
    side.insertBefore(x, side.firstChild);
    side.addEventListener('click', function (e) {
      if (e.target.closest('a') && doc.classList.contains('skuff-v')) { doc.classList.remove('skuff-v'); layout(); }
    });
  }

  /* ---------- scripture panel ---------- */
  function vis(id, fromClick) {
    var sec = id && document.getElementById(id);
    if (!sec || !skrift || !skrift.contains(sec)) return false;
    if (aktiv) aktiv.classList.remove('aktiv');
    aktiv = sec; sec.classList.add('aktiv');
    doc.classList.add('har-vers');
    if (fromClick && !open.skrift) { open.skrift = true; layout(); }
    skrift.scrollTop = 0;
    return true;
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href*="#ref-"]');
    if (!a || !art.contains(a)) return;
    var id = decodeURIComponent(a.hash.slice(1));
    if (vis(id, true)) { e.preventDefault(); }
  });
  if (skrift) {
    var lukk = skrift.querySelector('.lukk');
    if (lukk) lukk.addEventListener('click', function (e) {
      e.preventDefault();
      if (doc.classList.contains('dock-h')) { open.skrift = false; store.set('skrift', '0'); }
      if (aktiv) aktiv.classList.remove('aktiv');
      aktiv = null; doc.classList.remove('har-vers');
      layout();
    });
  }
  if (location.hash.indexOf('#ref-') === 0) vis(decodeURIComponent(location.hash.slice(1)), true);

  /* ---------- contents follows the reader ---------- */
  var heads = Array.prototype.slice.call(art.querySelectorAll('h2[id]'));
  var naa = bar.querySelector('.naa');
  function markHead() {
    var top = (bar.offsetHeight || 40) + 20, cur = null;
    for (var i = 0; i < heads.length; i++) {
      if (heads[i].getBoundingClientRect().top <= top) cur = heads[i]; else break;
    }
    var id = cur ? cur.id : '';
    document.querySelectorAll('.innhold-side a, .innhold a').forEach(function (a) {
      var on = id && a.getAttribute('href') === '#' + id;
      a.classList.toggle('naa', !!on);
      if (on) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
    });
    if (naa) naa.textContent = cur ? cur.textContent : '';
  }
  var ticking = false;
  window.addEventListener('scroll', function () {
    if (!ticking) { ticking = true; requestAnimationFrame(function () { ticking = false; markHead(); }); }
  }, { passive: true });
  window.addEventListener('resize', function () { layout(); markHead(); });

  /* ---------- text size ---------- */
  var size = parseFloat(store.get('storrelse')) || 1;
  function setSize(s) {
    size = Math.min(1.5, Math.max(0.85, Math.round(s * 100) / 100));
    doc.style.setProperty('--skala', size);
    store.set('storrelse', String(size));
  }
  setSize(size);
  btn('mindre').addEventListener('click', function () { setSize(size - 0.1); });
  btn('storre').addEventListener('click', function () { setSize(size + 0.1); });

  /* ---------- read aloud (the browser's own voices) ---------- */
  var synth = window.speechSynthesis;
  var les = btn('les'), stopp = btn('stopp');
  if (!synth || typeof SpeechSynthesisUtterance === 'undefined') {
    les.hidden = true;
  } else {
    var blocks = Array.prototype.slice.call(art.querySelectorAll('h1, h2, p, li, blockquote'))
      .filter(function (el) {
        return !el.closest('.verktoy, .innhold, .innhold-side, .metadata') &&
               !(el.tagName === 'P' && el.closest('li, blockquote'));
      });
    var lang = doc.lang === 'no' ? 'nb' : (doc.lang || 'en');
    var idx = -1, playing = false, current = null, gen = 0;
    var labels = { play: les.getAttribute('data-play'), pause: les.getAttribute('data-pause') };

    function voice() {
      var vs = synth.getVoices(), pre = lang === 'nb' ? ['nb', 'no', 'nn'] : [lang];
      for (var i = 0; i < vs.length; i++) {
        var l = (vs[i].lang || '').toLowerCase();
        for (var j = 0; j < pre.length; j++) if (l.indexOf(pre[j]) === 0) return vs[i];
      }
      return null;
    }
    function textOf(el) {
      var c = el.cloneNode(true);
      c.querySelectorAll('[lang="he"],[lang="grc"],[lang="arc"],[lang="syc"],[lang="gez"],sup').forEach(function (n) { n.remove(); });
      return (c.textContent || '').replace(/\s+/g, ' ').replace(/\(\s*\)/g, '').trim();
    }
    function mark(el) {
      if (current) current.classList.remove('leses');
      current = el;
      if (!el) return;
      el.classList.add('leses');
      var r = el.getBoundingClientRect();
      if (r.top < (bar.offsetHeight || 40) || r.bottom > window.innerHeight) el.scrollIntoView({ block: 'center', behavior: 'smooth' });
    }
    function setUi() {
      les.textContent = playing ? labels.pause : labels.play;
      les.setAttribute('aria-pressed', String(playing));
      stopp.hidden = !playing && idx < 0;
    }
    function speakFrom(i) {
      while (i < blocks.length && !textOf(blocks[i])) i++;
      if (i >= blocks.length) { stop(); return; }
      idx = i; mark(blocks[i]); var g = ++gen;
      var u = new SpeechSynthesisUtterance(textOf(blocks[i]));
      u.lang = lang; var v = voice(); if (v) u.voice = v;
      u.rate = parseFloat(store.get('fart')) || 1;
      u.onend = function () { if (playing && g === gen) speakFrom(i + 1); };
      synth.speak(u);
    }
    function firstVisible() {
      var top = (bar.offsetHeight || 40);
      for (var i = 0; i < blocks.length; i++) if (blocks[i].getBoundingClientRect().bottom > top) return i;
      return 0;
    }
    function stop() {
      playing = false; idx = -1; gen++; synth.cancel(); mark(null); setUi();
    }
    les.addEventListener('click', function () {
      if (playing) {            // pause: remember where we are
        playing = false; gen++; synth.cancel(); setUi(); return;
      }
      playing = true; synth.cancel();
      speakFrom(idx >= 0 ? idx : firstVisible());
      setUi();
    });
    stopp.addEventListener('click', stop);
    // Start reading from a paragraph by double-clicking it while reading is paused or playing
    art.addEventListener('dblclick', function (e) {
      if (idx < 0 && !playing) return;
      var el = e.target.closest('h1, h2, p, li, blockquote');
      var i = blocks.indexOf(el);
      if (i >= 0) { playing = true; synth.cancel(); speakFrom(i); setUi(); }
    });
    window.addEventListener('pagehide', function () { synth.cancel(); });
    setUi();
  }

  layout(); markHead();
})();
