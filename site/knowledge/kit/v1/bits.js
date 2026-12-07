// Knowledge kit v1, bit register. Needs core.js first. Each native toggle button marked
// data-kit-bit (aria-pressed, top bit first) is one bit. A press flips it; the table row whose
// header (th scope=row) holds the pressed pattern gets is-on and aria-current, the picture's slots
// [data-kit-v="i"] show the pattern, [data-kit-read] that row's readings ("unsigned 5, signed 5,
// hex 0x5", the words from the column headers), and the readout says both. Every row was drawn by
// scripts/knowledge_draw.py bit-states: nothing is converted here.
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
  // The page starts on the pattern its picture shows: mark that row without a word.
  show(false);
});
