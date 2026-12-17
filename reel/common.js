// Mesin animasi reel ODIS. Episode mengisi window.PROMPT/ORIG (opsional) dan window.extra(t) (opsional).
if (window.VAR) document.documentElement.classList.add('v-' + window.VAR);
window.KEY = window.KEY || {};
window.WORDS = window.WORDS || [];
const SECS = [...document.querySelectorAll('section.sc')];
window.SC = window.SC || SECS.map((s, i) => i * 5).concat([SECS.length * 5]);
const cl = x => Math.min(1, Math.max(0, x));
const ease = x => 1 - Math.pow(1 - cl(x), 3);
const back = x => { x = cl(x); const c = 1.70158; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const K = k => (window.KEY[k] !== undefined ? window.KEY[k] : 1e9);
document.querySelectorAll('.split').forEach(h => {
  const walk = node => [...node.childNodes].forEach(c => {
    if (c.nodeType === 3) {
      const f = document.createDocumentFragment();
      c.textContent.split(/(\s+)/).forEach(tok => {
        if (!tok) return;
        if (/^\s+$/.test(tok)) { f.appendChild(document.createTextNode(' ')); return; }
        const w = document.createElement('span'); w.className = 'w';
        [...tok].forEach(ch => { const l = document.createElement('span'); l.className = 'l'; l.textContent = ch; w.appendChild(l); });
        f.appendChild(w);
      });
      c.replaceWith(f);
    } else if (c.nodeType === 1 && c.tagName !== 'BR') walk(c);
  });
  walk(h);
});
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
function typeIt(lt) {
  const el = document.getElementById('typed'); if (!el || !window.PROMPT) return;
  const ORIG = window.ORIG || {}, dur = window.TYPE_DUR || 2.3, sw0 = window.SWAP_AT || 2.75;
  const keys = Object.keys(ORIG), swap = cl((lt - sw0) / 1.3);
  const parts = window.PROMPT.split(/(\{[^}]+\})/);
  const total = parts.reduce((a, p) => a + (p.startsWith('{') ? ORIG[p.slice(1, -1)].length : p.length), 0);
  const shown = Math.floor(total * cl((lt - 0.25) / dur));
  let n = 0, html = '';
  for (const p of parts) {
    if (p.startsWith('{')) {
      const v = p.slice(1, -1), o = ORIG[v];
      const vis = Math.max(0, Math.min(o.length, shown - n)); n += o.length;
      if (vis < o.length) { html += '<b>' + esc(o.slice(0, vis)) + '</b>'; break; }
      const on = swap * keys.length > keys.indexOf(v) + 0.2;
      html += on ? '<b class="on">' + esc(v) + '</b>' : '<b>' + esc(o) + '</b>';
    } else {
      const vis = Math.max(0, Math.min(p.length, shown - n)); n += p.length;
      html += esc(p.slice(0, vis));
      if (vis < p.length) break;
    }
  }
  el.innerHTML = html + (shown < total ? '<span style="background:#0B4650">&nbsp;</span>' : '');
}
let subLines = null;
function buildLines() {
  subLines = []; let cur = [];
  WORDS.forEach((w, i) => {
    cur.push(i);
    const ch = cur.map(j => WORDS[j][0]).join(' ').length, nx = WORDS[i + 1] ? WORDS[i + 1][0].length : 0;
    if (cur.length >= 4 || ch + nx + 1 > 24 || /[.,?!:]$/.test(w[0])) { subLines.push(cur); cur = []; }
  });
  if (cur.length) subLines.push(cur);
}
function setT(t) {
  const SC = window.SC, OUT = 0.3, N = SECS.length;
  let flash = 0;
  SC.slice(1, N).forEach(s => { if (t >= s - 0.04 && t < s + 0.14) flash = Math.max(flash, 0.45 * (1 - Math.abs(t - s - 0.03) / 0.12)); });
  document.getElementById('flash').style.opacity = Math.max(0, flash);
  let cur = 0; SC.forEach((v, i) => { if (i < N && t >= v) cur = i; });
  const cs = SECS[cur].classList, th = cs.contains('y') ? 'y' : cs.contains('l') ? 'l' : 'd';
  const H = document.documentElement; H.classList.toggle('th-l', th === 'l'); H.classList.toggle('th-y', th === 'y');
  document.getElementById('bgL').style.opacity = th === 'l' ? 1 : 0; document.getElementById('bgY').style.opacity = th === 'y' ? 1 : 0;
  SECS.forEach((el, k) => {
    const s = SC[k], e = SC[k + 1];
    let op = 0, sc = 1;
    if (t >= s && t < e + OUT) { op = 1; if (k < N - 1 && t >= e) { const p = ease((t - e) / OUT); op = 1 - p; sc = 1 + 0.08 * p; } }
    el.style.opacity = op; el.style.transform = `scale(${sc})`;
    if (!op) return;
    const lt = t - s;
    el.querySelectorAll('.a').forEach(a => { const p = ease((lt - parseFloat(a.dataset.d || 0)) / 0.5); a.style.opacity = p; a.style.translate = `0 ${(1 - p) * 40}px`; });
    el.querySelectorAll('.k').forEach(a => { const q = (t - K(a.dataset.key) - parseFloat(a.dataset.o || 0)) / 0.4; a.style.opacity = ease(q); a.style.transform = `translateY(${(1 - ease(q)) * 24}px) scale(${0.92 + 0.08 * back(cl(q))})`; });
    el.querySelectorAll('.pop').forEach(a => { const q = (t - K(a.dataset.key) - parseFloat(a.dataset.o || 0) + 0.1) / 0.45; a.style.opacity = cl(q * 3); a.style.transform = `scale(${0.6 + 0.4 * back(cl(q))})`; });
    el.querySelectorAll('[data-on]').forEach(a => a.classList.toggle('lit', t >= K(a.dataset.on)));
    el.querySelectorAll('.split').forEach(h => {
      const d0 = parseFloat(h.dataset.d || 0);
      h.querySelectorAll('.l').forEach((l, i) => { const p = ease((lt - d0 - i * 0.018) / 0.4); l.style.opacity = p; l.style.transform = `translateY(${(1 - p) * 36}px)`; });
    });
    const r0 = parseFloat(el.dataset.r0 || 0.7), rg = parseFloat(el.dataset.rg || 0.55);
    el.querySelectorAll('.r').forEach((r, i) => {
      const p = ease((lt - r0 - i * rg) / 0.45); r.style.opacity = p; r.style.translate = `0 ${(1 - p) * 24}px`;
      const c = r.querySelector('.it > i'); if (c) c.style.transform = `scale(${back(cl((lt - r0 - i * rg - 0.25) / 0.35))})`;
    });
    if (el.querySelector('#typed')) typeIt(lt);
  });
  if (window.extra) window.extra(t);
  const sub = document.getElementById('sub');
  if (!WORDS.length) { sub.innerHTML = ''; return; }
  if (!subLines) buildLines();
  const line = subLines.find(L => t >= WORDS[L[0]][1] - 0.05 && t < WORDS[L[L.length - 1]][2] + 0.2);
  sub.innerHTML = line ? line.map(i => `<i class="${t >= WORDS[i][1] && t < WORDS[i][2] ? 'on' : (t >= WORDS[i][2] ? 'done' : '')}">${WORDS[i][0]}</i>`).join('') : '';
}
setT(0);
