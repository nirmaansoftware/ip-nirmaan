// Knowledge kit v1, gates and truth table player. Needs core.js first. Each native toggle button
// marked data-kit-input (aria-pressed, in input order) is one input. A press flips it; the row of
// the table whose data-in matches the pressed inputs gets is-on and aria-current, the picture's
// slots [data-kit-in="i"] and [data-kit-out="j"] show that row's stored bits, and the readout says
// the row's data-say. Every row was drawn by scripts/knowledge_draw.py: nothing is evaluated here.
NKit.wire('gates', el => {
  const all = s => [...el.querySelectorAll(s)];
  const ins = all('[data-kit-input]'), rows = all('tr[data-in]');
  const out = el.querySelector('[data-kit-readout]');
  const on = b => b.getAttribute('aria-pressed') === 'true';

  const show = loud => {
    const key = ins.map(b => (on(b) ? '1' : '0')).join('');
    const row = rows.find(r => r.dataset.in === key);
    if (!row) return;
    rows.forEach(r => {
      r.classList.toggle('is-on', r === row);
      if (r === row) r.setAttribute('aria-current', 'true');
      else r.removeAttribute('aria-current');
    });
    all('[data-kit-in]').forEach(t => { t.textContent = row.dataset.in[t.dataset.kitIn]; });
    all('[data-kit-out]').forEach(t => { t.textContent = row.dataset.out[t.dataset.kitOut]; });
    el.dataset.kitRow = row.dataset.row;
    if (loud) NKit.say(out, row.dataset.say);
  };

  ins.forEach(b => b.addEventListener('click', () => {
    b.setAttribute('aria-pressed', String(!on(b)));
    show(true);
  }));
  // The page starts on its first row (every input off): mark it without a word.
  show(false);
});
