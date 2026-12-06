// The bug trap. The HTML already draws the trap at 120 tests; this only makes
// the slider work. Each square carries data-o, its place in a fixed order
// (everyday, calm situations first, the rarest corner last). Nothing is random:
// the same number of tests always lights the same squares and shows the same bugs.
{
  const range = document.getElementById('tests');
  const count = document.getElementById('tcount');
  const out = document.getElementById('trapout');
  const svg = document.getElementById('trap');
  if (range && count && out && svg) {
    const cells = Array.from(svg.querySelectorAll('.cell'));
    const bugs = Array.from(svg.querySelectorAll('.bug'));
    const total = cells.length;
    // Rare squares take more and more tests to reach: after t tests, the first
    // floor(sqrt(15 t)) squares in the order are tried (240 tests reach all 60).
    const tried = t => Math.min(total, Math.floor(Math.sqrt(15 * t)));
    const show = () => {
      const t = Number(range.value);
      const n = tried(t);
      cells.forEach(c => c.classList.toggle('on', Number(c.getAttribute('data-o')) < n));
      let found = 0;
      bugs.forEach(b => {
        const hit = Number(b.getAttribute('data-o')) < n;
        b.classList.toggle('found', hit);
        if (hit) found += 1;
      });
      count.textContent = String(t);
      out.textContent = `${n} of ${total} situations tried, ${found} of ${bugs.length} hidden bugs found`;
    };
    range.addEventListener('input', show);
    show();
  }
}
