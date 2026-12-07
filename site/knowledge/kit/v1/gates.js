// Knowledge kit v1, gates and truth table player. Needs core.js first. Each native toggle button
// marked data-kit-input (aria-pressed, in input order) is one input. A press flips it; the row of
// the table whose data-in matches the pressed inputs gets is-on and aria-current, the picture's
// slots [data-kit-in="i"] and [data-kit-out="j"] show that row's stored bits, and the readout says
// the row's data-say; data-nets fill [data-kit-net] slots, and [data-kit-wire] at 1 get is-on. With
// data-from (a loop), a press goes only to a row whose data-from names the row shown. Every row
// was drawn by scripts/knowledge_draw.py: nothing is evaluated here.
NKit.wire('gates', el => {
  const all = s => [...el.querySelectorAll(s)];
  const ins = all('[data-kit-input]'), rows = all('tr[data-in]');
  const out = el.querySelector('[data-kit-readout]');
  const on = b => b.getAttribute('aria-pressed') === 'true';
  const seq = rows.some(r => r.hasAttribute('data-from'));
  const live = r => !seq || !el.dataset.kitRow || r.dataset.from.split(' ').includes(el.dataset.kitRow);

  const show = loud => {
    const key = ins.map(b => (on(b) ? '1' : '0')).join('');
    const row = rows.find(r => r.dataset.in === key && live(r));
    if (!row) return;
    rows.forEach(r => {
      r.classList.toggle('is-on', r === row);
      if (r === row) r.setAttribute('aria-current', 'true');
      else r.removeAttribute('aria-current');
    });
    all('[data-kit-in]').forEach(t => { t.textContent = row.dataset.in[t.dataset.kitIn]; });
    all('[data-kit-out]').forEach(t => { t.textContent = row.dataset.out[t.dataset.kitOut]; });
    const nets = new Map((row.dataset.nets || '').split(' ').map(p => p.split('=')));
    all('[data-kit-net]').forEach(t => { t.textContent = nets.get(t.dataset.kitNet); });
    all('[data-kit-wire]').forEach(w => w.classList.toggle('is-on', nets.get(w.dataset.kitWire) === '1'));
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
