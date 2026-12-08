"""Add 'mark to revise' toggles to every Pass 1 and Final pass card of every guide, and a cross-guide list to index.html.

Cards carrying the attribute data-revise-default start out marked the first time a browser opens the
guide (tracked under 'w4020-revise-seeded'), so unmarking them afterwards sticks.

Re-runnable and independent of how a guide was built: it strips any earlier copy of its own
<style id="revise-css"> and <script id="revise-js"> blocks and injects fresh ones. Run it after
any script that regenerates a guide (build_g5.py, additions_*.py, build_guide.py):

    cd build && python3 revise_marks.py

The script in the page finds every <article class="card"> inside a Pass 1 tab at load time, so new
cards get a button without re-running this. Marks live in the browser's localStorage under the key
'w4020-revise' (shared by all pages of the site on the same browser and device).
"""
import glob, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

CSS = r"""
:root{--hl:#f2c14e;--hl-bg:#fff3c4;--hl-ink:#5c3a00;--hl-line:#d9a21b}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--hl:#f2c14e;--hl-bg:#3a3524;--hl-ink:#f5cf6e;--hl-line:#e0b040}}
:root[data-theme="dark"]{--hl:#f2c14e;--hl-bg:#3a3524;--hl-ink:#f5cf6e;--hl-line:#e0b040}
article.card.revise{background:var(--hl-bg);border-color:var(--hl-line);box-shadow:inset 6px 0 0 var(--hl-line)}
article.card.rv-flash{animation:rvflash 1.4s ease-out}
@keyframes rvflash{0%{outline:3px solid var(--hl-line);outline-offset:4px}100%{outline:3px solid transparent;outline-offset:4px}}
.rv-btn{margin-left:auto;align-self:center;font-family:var(--display,system-ui);font-size:.9rem;line-height:1.2;padding:.32rem .8rem;border-radius:999px;border:1px solid var(--rule,#ccc);background:var(--surface,#fff);color:var(--muted,#444);cursor:pointer;white-space:nowrap}
.rv-btn:hover{border-color:var(--hl-line);color:var(--hl-ink)}
.rv-btn[aria-pressed="true"]{background:var(--hl);border-color:var(--hl-line);color:#2a1d00;font-weight:600}
.rv-panel{background:var(--hl-bg);border:1px solid var(--hl-line);border-left:5px solid var(--hl-line);border-radius:6px;padding:.75rem 1.1rem;margin:0 0 1.4rem;font-family:var(--display,system-ui)}
.rv-panel h4{margin:0 0 .35rem;font-size:1rem;font-weight:600;color:var(--ink,inherit)}
.rv-panel ul{margin:.2rem 0 0;padding-left:1.1rem}
.rv-panel li{margin:.25rem 0;font-size:.95rem}
.rv-panel a{color:var(--ink,inherit);text-decoration:underline;text-decoration-color:var(--hl-line);text-underline-offset:3px}
.rv-panel .rv-when{color:var(--muted,#555);font-size:.85rem;margin-left:.4rem}
.rv-panel .rv-x,.rv-panel .rv-clear{font:inherit;font-size:.82rem;margin-left:.5rem;padding:.05rem .5rem;border-radius:999px;border:1px solid var(--hl-line);background:transparent;color:var(--hl-ink);cursor:pointer}
.rv-panel p{margin:.2rem 0;font-size:.93rem;color:var(--muted,#555);max-width:none}
.rv-badge{display:inline-block;margin-left:.4rem;padding:0 .45rem;border-radius:999px;background:var(--hl);color:#2a1d00;font-size:.78rem;font-weight:600;line-height:1.5}
@media print{.rv-btn,.rv-panel,.rv-badge{display:none}}
"""

JS = r"""
(function () {
  var KEY = 'w4020-revise';
  function load() { try { return JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { return {}; } }
  function save(m) { try { localStorage.setItem(KEY, JSON.stringify(m)); } catch (e) {} }
  function when(t) {
    var d = new Date(t), days = Math.floor((Date.now() - t) / 864e5);
    var s = d.toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
    return 'marked ' + (days < 1 ? 'today' : days === 1 ? 'yesterday' : s);
  }
  function el(tag, cls, txt) { var e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }
  var gm = location.pathname.match(/guide-(\d+)\.html/);

  // ---------------- index page: one list across all guides ----------------
  if (!gm) {
    var main = document.querySelector('main'); if (!main) return;
    var box = el('section', 'rv-panel'); box.id = 'rv-index';
    var firstH2 = main.querySelector('h2');
    main.insertBefore(box, firstH2 || null);
    function paintIndex() {
      var m = load(), ids = Object.keys(m);
      box.innerHTML = '';
      box.appendChild(el('h4', null, '★ Marked to revise (' + ids.length + ')'));
      if (!ids.length) { box.appendChild(el('p', null, 'Nothing marked yet. In any guide, press “☆ Revise” on a Pass 1 card and it will be listed here.')); return; }
      ids.sort(function (a, b) { return (m[a].g - m[b].g) || String(m[a].c).localeCompare(String(m[b].c), undefined, { numeric: true }); });
      var ul = el('ul'); var lastG = null;
      ids.forEach(function (id) {
        var r = m[id], li = el('li');
        var a = el('a', null, 'Guide ' + r.g + ' · ' + r.c + ' ' + r.h);
        a.href = 'guide-' + r.g + '.html?card=' + encodeURIComponent(id) + '#' + r.v;
        li.appendChild(a); li.appendChild(el('span', 'rv-when', when(r.t)));
        var x = el('button', 'rv-x', 'unmark'); x.type = 'button';
        x.addEventListener('click', function () { var mm = load(); delete mm[id]; save(mm); paintIndex(); });
        li.appendChild(x); ul.appendChild(li);
      });
      box.appendChild(ul);
    }
    window.addEventListener('storage', function (e) { if (e.key === KEY) paintIndex(); });
    paintIndex();
    return;
  }

  // ---------------- guide page ----------------
  var G = +gm[1];
  var cards = [].slice.call(document.querySelectorAll('section.view[id^="pass1"] article.card, section.view[id^="final"] article.card'));
  var info = {};
  cards.forEach(function (card) {
    var view = card.closest('section.view').id;
    var cidEl = card.querySelector('.cid'), h3 = card.querySelector('h3');
    var c = cidEl ? cidEl.textContent.trim() : card.id, h = h3 ? h3.textContent.trim() : '';
    info[card.id] = { v: view, c: c, h: h, card: card };
    var btn = el('button', 'rv-btn'); btn.type = 'button';
    btn.setAttribute('aria-label', 'Mark ' + c + ' to revise');
    btn.addEventListener('click', function () {
      var m = load();
      if (m[card.id]) delete m[card.id]; else m[card.id] = { g: G, v: view, c: c, h: h, t: Date.now() };
      save(m); paint();
    });
    var header = card.querySelector('header') || card;
    var meta = header.querySelector('.meta');
    header.insertBefore(btn, meta || null);
    info[card.id].btn = btn;
  });

  // cards built with data-revise-default start marked, once per browser; unmarking them sticks
  (function () {
    var SK = 'w4020-revise-seeded', seen;
    try { seen = JSON.parse(localStorage.getItem(SK) || '{}') || {}; } catch (e) { seen = {}; }
    var m = load(), ch = false;
    cards.forEach(function (card) {
      if (!card.hasAttribute('data-revise-default') || seen[card.id]) return;
      seen[card.id] = 1; ch = true;
      if (!m[card.id]) { var i = info[card.id]; m[card.id] = { g: G, v: i.v, c: i.c, h: i.h, t: Date.now() }; }
    });
    if (ch) { save(m); try { localStorage.setItem(SK, JSON.stringify(seen)); } catch (e) {} }
  })();

  // keep stored titles current for this guide's cards
  (function () { var m = load(), ch = false; Object.keys(m).forEach(function (id) { var i = info[id]; if (m[id].g === G && i && (m[id].h !== i.h || m[id].c !== i.c || m[id].v !== i.v)) { m[id].h = i.h; m[id].c = i.c; m[id].v = i.v; ch = true; } }); if (ch) save(m); })();

  function goTo(id) {
    var i = info[id]; if (!i) return;
    if (location.hash.slice(1) !== i.v) location.hash = i.v;
    setTimeout(function () {
      i.card.scrollIntoView({ block: 'start' });
      i.card.classList.remove('rv-flash'); void i.card.offsetWidth; i.card.classList.add('rv-flash');
    }, 60);
  }
  function listFor(ids, m, withLecture) {
    var ul = el('ul');
    ids.forEach(function (id) {
      var r = m[id], i = info[id], li = el('li');
      if (i) {
        var a = el('a', null, r.c + ' ' + r.h); a.href = '#' + i.v;
        a.addEventListener('click', function (e) { e.preventDefault(); goTo(id); });
        li.appendChild(a);
      } else { li.appendChild(el('span', null, r.c + ' ' + r.h + ' (no longer in this guide)')); }
      li.appendChild(el('span', 'rv-when', when(r.t)));
      var x = el('button', 'rv-x', 'unmark'); x.type = 'button';
      x.addEventListener('click', function () { var mm = load(); delete mm[id]; save(mm); paint(); });
      li.appendChild(x); ul.appendChild(li);
    });
    return ul;
  }
  function sortIds(ids, m) { return ids.sort(function (a, b) { return String(m[a].c).localeCompare(String(m[b].c), undefined, { numeric: true }); }); }

  // panels: one per Pass 1 tab, one on Start
  var tabPanels = {};
  [].forEach.call(document.querySelectorAll('section.view[id^="pass1"], section.view[id^="final"]'), function (sec) {
    var p = el('div', 'rv-panel'); var h1 = sec.querySelector('h1');
    sec.insertBefore(p, h1 ? h1.nextSibling : sec.firstChild); tabPanels[sec.id] = p;
  });
  var start = document.getElementById('start'), startPanel = null;
  if (start) { startPanel = el('div', 'rv-panel'); var sh1 = start.querySelector('h1'); start.insertBefore(startPanel, sh1 ? sh1.nextSibling : start.firstChild); }
  var navLinks = [].slice.call(document.querySelectorAll('nav a[data-view^="pass1"], nav a[data-view^="final"]'));
  var clearArmed = false;

  function paint() {
    var m = load();
    var mine = Object.keys(m).filter(function (id) { return m[id].g === G; });
    cards.forEach(function (card) {
      var on = !!m[card.id], b = info[card.id].btn;
      card.classList.toggle('revise', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      b.textContent = on ? '★ Revise' : '☆ Revise';
      b.title = on ? 'Marked to revise (' + when(m[card.id].t) + '). Click to unmark.' : 'Mark this card to revise next time';
    });
    Object.keys(tabPanels).forEach(function (v) {
      var p = tabPanels[v], ids = sortIds(mine.filter(function (id) { return m[id].v === v; }), m);
      p.innerHTML = ''; p.style.display = ids.length ? '' : 'none';
      if (ids.length) { p.appendChild(el('h4', null, '★ Marked to revise in this lecture (' + ids.length + ')')); p.appendChild(listFor(ids, m)); }
    });
    if (startPanel) {
      startPanel.innerHTML = '';
      startPanel.appendChild(el('h4', null, '★ Marked to revise in this guide (' + mine.length + ')'));
      if (!mine.length) startPanel.appendChild(el('p', null, 'Nothing marked yet. Press “☆ Revise” on any Pass 1 card to highlight it; it will be listed here and on the home page, and stays marked in this browser until you unmark it.'));
      else {
        startPanel.appendChild(listFor(sortIds(mine, m), m));
        var clr = el('button', 'rv-clear', 'clear all marks in this guide'); clr.type = 'button';
        clr.addEventListener('click', function () {
          if (!clearArmed) { clearArmed = true; clr.textContent = 'click again to clear all ' + mine.length; setTimeout(function () { clearArmed = false; paint(); }, 3000); return; }
          var mm = load(); mine.forEach(function (id) { delete mm[id]; }); save(mm); clearArmed = false; paint();
        });
        var p = el('p'); p.appendChild(clr); startPanel.appendChild(p);
      }
    }
    navLinks.forEach(function (a) {
      var n = mine.filter(function (id) { return m[id].v === a.dataset.view; }).length;
      var bdg = a.querySelector('.rv-badge');
      if (n) { if (!bdg) { bdg = el('span', 'rv-badge'); a.appendChild(bdg); } bdg.textContent = '★ ' + n; bdg.title = n + ' marked to revise'; }
      else if (bdg) bdg.remove();
    });
  }
  window.addEventListener('storage', function (e) { if (e.key === KEY) paint(); });
  paint();

  var want = new URLSearchParams(location.search).get('card');
  if (want) goTo(want);
})();
"""

def inject(path):
    s = open(path, encoding="utf-8").read()
    s = re.sub(r'<style id="revise-css">.*?</style>\s*', "", s, flags=re.S)
    s = re.sub(r'<script id="revise-js">.*?</script>\s*', "", s, flags=re.S)
    assert s.count("</head>") == 1 and s.count("</body>") == 1, path
    s = s.replace("</head>", f'<style id="revise-css">{CSS}</style>\n</head>', 1)
    s = s.replace("</body>", f'<script id="revise-js">{JS}</script>\n</body>', 1)
    open(path, "w", encoding="utf-8").write(s)

if __name__ == "__main__":
    pages = sorted(glob.glob(os.path.join(ROOT, "guide-*.html"))) + [os.path.join(ROOT, "index.html")]
    for p in pages:
        inject(p); print("revise marks:", os.path.basename(p))
