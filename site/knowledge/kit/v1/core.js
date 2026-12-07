// Knowledge kit v1 core. What each part does: site/README.md, "Knowledge kit".
(() => {
const root = document.documentElement;
const motion = () => root.classList.contains('motion');
const timers = new WeakMap();
const say = (el, ...parts) => {
const text = parts.join(' ').replace(/\s+/g, ' ').trim();
clearTimeout(timers.get(el));
el.textContent = '';
if (text) timers.set(el, setTimeout(() => { el.textContent = text; }, 40));
};
const KEYS = { ArrowLeft: -1, ArrowRight: 1, Home: -1e9, End: 1e9 };
const keys = (el, step) => el.addEventListener('keydown', e => {
const d = KEYS[e.key];
if (d === undefined || e.altKey || e.ctrlKey || e.metaKey || /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName)) return;
e.preventDefault();
step(d);
});
const once = (el, fn) => {
if (!motion()) return;
const io = new IntersectionObserver(es => {
if (es.some(e => e.isIntersecting)) { io.disconnect(); fn(); }
}, { threshold: 0.4 });
io.observe(el);
};
const play = el => {
el.classList.remove('is-playing');
void el.offsetWidth;
el.classList.add('is-playing');
};
const wire = (name, fn) => {
const go = () => document.querySelectorAll(`[data-kit~="${name}"]`).forEach(el => {
const done = (el.dataset.kitReady || '').split(' ').filter(Boolean);
if (done.includes(name)) return;
fn(el);
el.dataset.kitReady = done.concat(name).join(' ');
});
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go);
else go();
};
const hold = el => {
const held = el.hasAttribute('data-kit-predict') ? [...el.querySelectorAll('[data-kit-answer]'),
...(el.id ? document.querySelectorAll(`[data-kit-answer="${CSS.escape(el.id)}"]`) : [])] : [];
held.forEach(a => a.classList.add('kit-hidden'));
return () => held.splice(0).forEach(a => a.classList.remove('kit-hidden'));
};
window.NKit = Object.freeze({ motion, say, keys, once, play, wire, hold });
wire('play', el => {
once(el, () => play(el));
el.querySelectorAll('[data-kit-replay]').forEach(b => b.addEventListener('click', () => play(el)));
});
const opened = [];
addEventListener('beforeprint', () => document.querySelectorAll('details.deeper:not([open])').forEach(d => {
d.open = true;
opened.push(d);
}));
addEventListener('afterprint', () => { opened.splice(0).forEach(d => { d.open = false; }); });
})();
