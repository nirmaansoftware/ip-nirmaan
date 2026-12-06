// The chip river: one button per link. Pressing it lights that link in the
// picture and writes its company names (alphabetical) and India's position in
// the readout. Both are read from the page's own sections (the table and the
// India line in each Go deeper), so the readout always says what the page says.
{
const pick = document.getElementById('pick');
const out = document.getElementById('readout');
const buttons = [...pick.querySelectorAll('button')];

const show = k => {
  buttons.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.k === k)));
  document.querySelectorAll('.stn').forEach(g => g.classList.toggle('on', g.dataset.k === k));
  const sec = document.getElementById(k);
  const label = sec.querySelector('.stop').textContent.replace(/^Link \d+: /, '');
  const names = [...sec.querySelectorAll('table.who tbody th[scope=row]')]
    .map(th => th.textContent.trim())
    .sort((a, b) => a.localeCompare(b, 'en', { sensitivity: 'base' }));
  const india = sec.querySelector('.india').textContent.trim();
  out.textContent = `${label}. Some of the companies: ${names.join(', ')}. ${india}`;
};

pick.addEventListener('click', e => {
  const b = e.target.closest('button');
  if (b) show(b.dataset.k);
});
}
