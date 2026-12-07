// One phone, many chips: Back and Next (or a tap on a chip) light one chip in the picture,
// and the readout copies that chip's line from the list on the page.
{
const lines = [...document.querySelectorAll('#parts li')].map(li => li.textContent.trim());
const out = document.getElementById('readout');
const back = document.getElementById('back');
const next = document.getElementById('next');
let at = -1;

const show = i => {
  at = Math.max(0, Math.min(lines.length - 1, i));
  document.querySelectorAll('.chp').forEach(g => g.classList.toggle('on', Number(g.dataset.k) === at));
  out.textContent = `Chip ${at + 1} of ${lines.length}. ${lines[at]}`;
  back.disabled = at === 0;
  next.disabled = at === lines.length - 1;
};

back.disabled = true;
back.addEventListener('click', () => show(at - 1));
next.addEventListener('click', () => show(at + 1));
document.querySelectorAll('.chp').forEach(g => g.addEventListener('click', () => show(Number(g.dataset.k))));
}
