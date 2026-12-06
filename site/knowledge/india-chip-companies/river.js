// India on the chip river: a pressed link lights up in the picture, and the
// readout copies that link's India line and company names from the page.
{
const pick = document.getElementById('pick');
const out = document.getElementById('readout');
const buttons = [...pick.querySelectorAll('button')];

const show = k => {
  buttons.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.k === k)));
  document.querySelectorAll('.stn').forEach(g => g.classList.toggle('on', g.dataset.k === k));
  const line = document.querySelector(`.india[data-k="${k}"]`).textContent.trim();
  const names = [...new Set([...document.querySelectorAll(`table.who[data-k="${k}"] tbody th[scope=row]`)]
    .map(th => th.textContent.trim()))]
    .sort((a, b) => a.localeCompare(b, 'en', { sensitivity: 'base' }));
  out.textContent = names.length ? `${line} Some companies: ${names.join(', ')}.` : line;
};

pick.addEventListener('click', e => {
  const b = e.target.closest('button');
  if (b) show(b.dataset.k);
});
}
