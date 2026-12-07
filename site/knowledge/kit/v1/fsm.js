NKit.wire('fsm', el => {
const q = s => el.querySelector(s);
const all = s => [...el.querySelectorAll(s)];
const rows = all('tr[data-step]'), states = all('.kd-state'), arcs = all('.kd-arc');
const back = q('[data-kit-back]'), next = q('[data-kit-next]'), out = q('[data-kit-readout]');
const say = el.dataset.kitSay || '{k}: {s}, {i}, {o}, {n}';
const KEY = { k: 'clock', s: 'state', i: 'in', o: 'out', n: 'next' };
const n = rows.length;
let at = -1;
const mark = (node, on) => {
node.classList.toggle('is-on', on);
if (on) node.setAttribute('aria-current', 'step');
else node.removeAttribute('aria-current');
};
const show = i => {
const had = document.activeElement;
at = Math.max(0, Math.min(n - 1, i));
const d = rows[at].dataset;
el.dataset.kitStep = at;
reveal();
rows.forEach((r, k) => mark(r, k === at));
states.forEach(g => mark(g, g.dataset.state === d.state));
arcs.forEach(g => mark(g, g.dataset.t === d.t));
NKit.say(out, say.replace(/\{([ksion])\}/g, (m, c) => d[KEY[c]]));
back.disabled = at === 0;
next.disabled = at === n - 1;
if (had === back && back.disabled) next.focus();
if (had === next && next.disabled) back.focus();
};
back.disabled = true;
back.addEventListener('click', () => show(at - 1));
next.addEventListener('click', () => show(at + 1));
NKit.keys(el, d => show(d < -1 ? 0 : d > 1 ? n - 1 : at + d));
const reveal = NKit.hold(el);
});
