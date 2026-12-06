// The chip's trip after the printer: Back and Next (or a tap on a station) light one
// station in the picture, and the readout copies that station's line from the list on the page.
{
const lines = [...document.querySelectorAll('#trip li')].map(li => li.textContent.trim());
const out = document.getElementById('readout');
const back = document.getElementById('back');
const next = document.getElementById('next');
let at = -1;

const show = i => {
  at = Math.max(0, Math.min(lines.length - 1, i));
  document.querySelectorAll('.stn').forEach(g => g.classList.toggle('on', Number(g.dataset.k) === at));
  out.textContent = `Stop ${at + 1} of ${lines.length}. ${lines[at]}`;
  back.disabled = at === 0;
  next.disabled = at === lines.length - 1;
};

back.disabled = true;
back.addEventListener('click', () => show(at - 1));
next.addEventListener('click', () => show(at + 1));
document.querySelectorAll('.stn').forEach(g => g.addEventListener('click', () => show(Number(g.dataset.k))));
}
