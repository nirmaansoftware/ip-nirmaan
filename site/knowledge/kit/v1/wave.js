NKit.wire('wave', el => {
const q = s => el.querySelector(s);
const pts = [...el.querySelectorAll('.kd-cycle')];
const rows = [...el.querySelectorAll('tr[data-cycle]')];
const cur = q('.kd-cursor'), back = q('[data-kit-back]'), next = q('[data-kit-next]'), out = q('[data-kit-readout]');
const say = el.dataset.kitSay || '{t}: {v}';
const n = pts.length;
let at = -1;
const mark = (node, on) => {
node.classList.toggle('is-on', on);
if (on) node.setAttribute('aria-current', 'time');
else node.removeAttribute('aria-current');
};
const show = i => {
const had = document.activeElement;
at = Math.max(0, Math.min(n - 1, i));
const p = pts[at].dataset;
el.dataset.kitStep = at;
reveal();
cur.style.transform = `translateX(${p.x0}px)`;
pts.forEach((g, k) => mark(g, k === at));
rows.forEach(r => mark(r, r.dataset.cycle === p.cycle));
NKit.say(out, say.replace('{t}', p.time).replace('{v}', p.values.split(';').join(', ')));
back.disabled = at === 0;
next.disabled = at === n - 1;
if (had === back && back.disabled) next.focus();
if (had === next && next.disabled) back.focus();
};
back.disabled = true;
back.addEventListener('click', () => show(at - 1));
next.addEventListener('click', () => show(at + 1));
pts.forEach((g, k) => g.addEventListener('click', () => show(k)));
NKit.keys(el, d => show(d < -1 ? 0 : d > 1 ? n - 1 : at + d));
const reveal = NKit.hold(el);
});
