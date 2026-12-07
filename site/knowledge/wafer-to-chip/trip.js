// The chip's trip after the printer: a station's button, Back and Next (or a tap on a station in
// the picture) light one station, press its button, and the readout copies that station's line
// from the list on the page.
{
const lines = [...document.querySelectorAll('#trip li')].map(li => li.textContent.trim());
const out = document.getElementById('readout');
const back = document.getElementById('back');
const next = document.getElementById('next');
let at = -1;

const show = i => {
  at = Math.max(0, Math.min(lines.length - 1, i));
  document.querySelectorAll('.stn').forEach(g => g.classList.toggle('on', Number(g.dataset.k) === at));
  document.querySelectorAll('.sk').forEach(b => b.setAttribute('aria-pressed', Number(b.dataset.k) === at));
  out.textContent = `Stop ${at + 1} of ${lines.length}. ${lines[at]}`;
  back.disabled = at === 0;
  next.disabled = at === lines.length - 1;
};

back.disabled = true;
back.addEventListener('click', () => show(at - 1));
next.addEventListener('click', () => show(at + 1));
document.querySelectorAll('.stn, .sk').forEach(el => el.addEventListener('click', () => show(Number(el.dataset.k))));
}
