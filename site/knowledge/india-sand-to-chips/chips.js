// The map, its pin list and every step of the chip-printing stepper are drawn in the HTML; this
// only shows one stored step at a time. Runs at the end of the body, so every target element exists.
{
const steps = document.querySelectorAll('#steptxt .st');
const dots = document.querySelectorAll('#dots button');
const last = steps.length - 1;
let cur = [...steps].findIndex(s => s.classList.contains('cur'));

const show = i => {
  cur = Math.max(0, Math.min(last, i));
  document.getElementById('xsec').setAttribute('class', 's' + cur);
  steps.forEach((s, n) => s.classList.toggle('cur', n === cur));
  dots.forEach((b, n) => b.setAttribute('aria-current', n === cur ? 'step' : 'false'));
  document.querySelectorAll('#legend span').forEach(s => s.classList.toggle('off', !s.dataset.on.includes(cur)));
  document.getElementById('prev').disabled = cur === 0;
  document.getElementById('next').disabled = cur === last;
};

dots.forEach((b, n) => b.addEventListener('click', () => show(n)));
document.getElementById('prev').addEventListener('click', () => show(cur - 1));
document.getElementById('next').addEventListener('click', () => show(cur + 1));
document.getElementById('print').addEventListener('keydown', e => {
  if (e.key === 'ArrowRight') show(cur + 1);
  if (e.key === 'ArrowLeft') show(cur - 1);
});
show(cur);
}
