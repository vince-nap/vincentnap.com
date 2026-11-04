/* ============================================================================
   vincentnap.com — the presentations of the Theses tab.

   The slides live in /assets/thesis/decks.html, one <template id="deck-…"> per
   thesis, and are fetched the first time a presentation opens (the landing page
   stays light). The file is this site's own, so it is parsed with DOMParser and
   its slides cloned in; nothing in it runs.

   A slide is one <section class="dia">. Everything in it with class "b" builds
   in, in document order (--i); the children of a chart group with class "reeks"
   get their own order (--j) for the bars, cells and lines (see site.css).
   Numbers with data-tel count up to their value.

   Keys: ← → (also PageUp/PageDown, Space), Home, End, Escape. On a touch screen
   a sideways swipe turns the page.
   ========================================================================== */
const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const pad = (n) => String(n).padStart(2, '0');

export function createDecks({ onOpen = () => {}, onClose = () => {}, requestClose = () => {} } = {}) {
  const deck = document.getElementById('deck');
  const podium = deck.querySelector('.deck-podium');
  const titel = deck.querySelector('.deck-titel');
  const nu = deck.querySelector('.deck-nu');
  const van = deck.querySelector('.deck-van');
  const voortgang = deck.querySelector('.deck-voortgang');
  const vorige = deck.querySelector('.deck-vorige');
  const volgende = deck.querySelector('.deck-volgende');
  const download = deck.querySelector('.deck-download');
  const meldt = deck.querySelector('.deck-status');
  const scan = document.createElement('span');
  scan.className = 'deck-scan';

  let library = null;          // Promise of the parsed decks.html
  let current = null;          // id of the open deck
  let slides = [], dots = [], at = -1, opener = null, counting = 0, hideTimer = 0;

  const load = () => {
    library ||= fetch(deck.dataset.bron, { credentials: 'same-origin' })
      .then((r) => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.text(); })
      .then((text) => new DOMParser().parseFromString(text, 'text/html'))
      .catch((err) => { library = null; throw err; });
    return library;
  };

  function message(text, cls = '') {
    const p = document.createElement('p');
    p.className = `deck-melding ${cls}`;
    p.textContent = text;
    podium.replaceChildren(p);
  }

  // everything behind the deck is out of reach while it is open
  function setInert(on) {
    for (const el of document.body.children) if (el !== deck) el.inert = on;
  }

  async function open(id) {
    if (current === id) return;
    const first = !current;
    current = id;
    if (first) {
      opener = document.activeElement;
      clearTimeout(hideTimer);
      deck.hidden = false;
      setInert(true);
      requestAnimationFrame(() => deck.classList.add('zichtbaar'));
      deck.focus({ preventScroll: true });
      onOpen(id);
    }
    titel.textContent = '';
    download.hidden = true;
    voortgang.replaceChildren();
    nu.textContent = '00';
    van.textContent = '';
    slides = []; dots = []; at = -1;
    message('Loading the presentation', 'laden');

    let doc;
    try { doc = await load(); } catch (err) {
      console.warn('presentation unavailable:', err);
      if (current === id) message('The presentation could not be loaded. Close it and try again.');
      return;
    }
    if (current !== id) return;                               // closed or switched meanwhile
    const tpl = doc.getElementById(`deck-${id}`);
    if (!tpl || tpl.tagName !== 'TEMPLATE') { requestClose(); return; }

    const content = document.importNode(tpl.content, true);
    podium.replaceChildren(scan, content);
    slides = [...podium.querySelectorAll('.dia')];
    slides.forEach(prepare);
    titel.textContent = tpl.dataset.titel || '';
    deck.setAttribute('aria-label', `Presentation: ${tpl.dataset.titel || ''}`);
    if (tpl.dataset.docx) {
      download.href = tpl.dataset.docx;
      download.setAttribute('download', tpl.dataset.docxNaam || '');
      download.hidden = false;
    }
    van.textContent = `/ ${pad(slides.length)}`;
    dots = slides.map((s, k) => {
      const li = document.createElement('li');
      const b = document.createElement('button');
      b.type = 'button';
      b.setAttribute('aria-label', `Slide ${k + 1}: ${s.getAttribute('aria-label') || ''}`);
      b.addEventListener('click', () => go(k));
      li.append(b);
      voortgang.append(li);
      return b;
    });
    go(0);
  }

  function close() {
    if (!current) return;
    current = null;
    cancelAnimationFrame(counting);
    deck.classList.remove('zichtbaar');
    setInert(false);
    hideTimer = setTimeout(() => { deck.hidden = true; podium.replaceChildren(); }, 380);
    if (opener && opener.isConnected) opener.focus({ preventScroll: true });
    opener = null;
    onClose();
  }

  // number the builds once, when the slides arrive
  function prepare(slide) {
    slide.querySelectorAll('.b').forEach((el, k) => el.style.setProperty('--i', k));
    slide.querySelectorAll('.reeks').forEach((g) => [...g.children].forEach((c, k) => c.style.setProperty('--j', k)));
  }

  function go(i) {
    if (!slides.length) return;
    i = Math.max(0, Math.min(slides.length - 1, i));
    if (i === at) return;
    at = i;
    slides.forEach((s, k) => {
      const on = k === i;
      s.classList.toggle('actief', on);
      s.classList.toggle('voorbij', k < i);
      s.inert = !on;
      s.setAttribute('aria-hidden', String(!on));
    });
    slides[i].scrollTop = 0;
    dots.forEach((d, k) => {
      d.classList.toggle('gezien', k < i);
      if (k === i) d.setAttribute('aria-current', 'step'); else d.removeAttribute('aria-current');
    });
    nu.textContent = pad(i + 1);
    vorige.disabled = i === 0;
    volgende.disabled = i === slides.length - 1;
    meldt.textContent = `Slide ${i + 1} of ${slides.length}: ${slides[i].getAttribute('aria-label') || ''}`;
    if (!reduced) {
      scan.classList.remove('loopt');
      void scan.offsetWidth;                                  // restart the scan line
      scan.classList.add('loopt');
    }
    count(slides[i]);
  }

  // the numbers on a slide count up to their value as it builds in
  function count(slide) {
    cancelAnimationFrame(counting);
    const els = [...slide.querySelectorAll('[data-tel]')];
    if (!els.length) return;
    const fmt = (el, v) => {
      const dec = +el.dataset.dec || 0;
      el.textContent = `${el.dataset.pre || ''}${v.toLocaleString('en-GB', { minimumFractionDigits: dec, maximumFractionDigits: dec })}${el.dataset.post || ''}`;
    };
    if (reduced) { els.forEach((el) => fmt(el, +el.dataset.tel)); return; }
    const t0 = performance.now() + 300, dur = 1100;
    const ease = (t) => 1 - Math.pow(1 - t, 3);
    const step = (now) => {
      const t = Math.max(0, Math.min(1, (now - t0) / dur));
      els.forEach((el) => fmt(el, +el.dataset.tel * ease(t)));
      if (t < 1) counting = requestAnimationFrame(step);
    };
    els.forEach((el) => fmt(el, 0));
    counting = requestAnimationFrame(step);
  }

  /* ---------- controls ---------- */
  vorige.addEventListener('click', () => go(at - 1));
  volgende.addEventListener('click', () => go(at + 1));
  deck.querySelector('.deck-sluit').addEventListener('click', () => requestClose());
  deck.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); requestClose(); return; }
    const onControl = e.target.closest('button, a');
    if (['ArrowRight', 'PageDown'].includes(e.key) || (e.key === ' ' && !onControl)) { e.preventDefault(); go(at + 1); }
    else if (['ArrowLeft', 'PageUp'].includes(e.key)) { e.preventDefault(); go(at - 1); }
    else if (e.key === 'Home') { e.preventDefault(); go(0); }
    else if (e.key === 'End') { e.preventDefault(); go(slides.length - 1); }
  });

  // a sideways swipe turns the page; an up-and-down one scrolls the slide
  let sx = 0, sy = 0, swiping = false;
  podium.addEventListener('pointerdown', (e) => {
    if (e.pointerType === 'mouse') return;
    sx = e.clientX; sy = e.clientY; swiping = true;
  });
  podium.addEventListener('pointerup', (e) => {
    if (!swiping) return;
    swiping = false;
    const dx = e.clientX - sx, dy = e.clientY - sy;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.4) go(at + (dx < 0 ? 1 : -1));
  });
  podium.addEventListener('pointercancel', () => { swiping = false; });

  return { open, close, isOpen: () => current !== null };
}
