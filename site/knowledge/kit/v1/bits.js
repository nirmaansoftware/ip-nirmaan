NKit.wire('bits', el => {
const all = s => [...el.querySelectorAll(s)];
const flips = all('[data-kit-bit]'), keys = all('th[scope="row"]'), heads = all('th[scope="col"]');
const out = el.querySelector('[data-kit-readout]');
const on = b => b.getAttribute('aria-pressed') === 'true';
const show = loud => {
const key = flips.map(b => (on(b) ? '1' : '0')).join('');
const th = keys.find(t => t.textContent === key);
if (!th) return;
const row = th.parentNode;
keys.forEach(t => {
const r = t.parentNode;
r.classList.toggle('is-on', r === row);
if (r === row) r.setAttribute('aria-current', 'true');
else r.removeAttribute('aria-current');
});
const read = [...row.querySelectorAll('td')].map((td, i) => `${heads[i + 1].textContent} ${td.textContent}`).join(', ');
all('[data-kit-v]').forEach(t => { t.textContent = key[t.dataset.kitV]; });
all('[data-kit-read]').forEach(t => { t.textContent = read; });
el.dataset.kitBits = key;
if (loud) NKit.say(out, `${heads[0].textContent} ${key},`, read);
};
flips.forEach(b => b.addEventListener('click', () => {
b.setAttribute('aria-pressed', String(!on(b)));
show(true);
}));
show(false);
});
