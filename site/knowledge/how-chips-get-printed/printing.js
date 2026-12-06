// Draws the machine cutaway, prints the wafer field by field, compares the
// three lights, and runs the line-up slider. Runs at the end of the body, so
// every target element exists.
{
const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const $ = id => document.getElementById(id);

// 1. The machine, cut open (viewBox 420 x 420; parts down the left, labels on the right).
{
  const lenses = [160, 190, 220, 250, 280].map((y, i) => {
    const w = 50 - i * 6;
    return `<ellipse cx="150" cy="${y}" rx="${w}" ry="7" fill="#cfe3ff" fill-opacity=".75" stroke="#8fb3e6"/>`;
  }).join('');
  const chrome = [[84, 104], [116, 128], [140, 160], [172, 184], [196, 216]].map(([a, b]) => `<rect x="${a}" y="118" width="${b - a}" height="10" fill="#3b3f55"/>`).join('');
  const label = (y, n, t, x0) => `<path d="M${x0} ${y}H262" stroke="var(--soft)" stroke-width="1.5" stroke-dasharray="3 3"/>` +
    (n ? `<circle cx="280" cy="${y}" r="12" style="fill:var(--ink)"/><text x="280" y="${y + 5}" text-anchor="middle" font-size="14" font-weight="800" font-family="Hanken Grotesk,sans-serif" style="fill:var(--bg)">${n}</text>` : '') +
    `<text class="lbl" x="${n ? 298 : 270}" y="${y + 5}">${t}</text>`;
  $('machine').innerHTML = `
<defs><linearGradient id="mw" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#cfd9ff"/><stop offset=".35" stop-color="#f3cdfb"/><stop offset=".65" stop-color="#c9f7ec"/><stop offset="1" stop-color="#fff0b8"/></linearGradient></defs>
<rect x="90" y="14" width="120" height="48" rx="10" style="fill:var(--metal)"/>
<ellipse cx="150" cy="44" rx="34" ry="9" fill="#c4b5fd"/><ellipse cx="150" cy="44" rx="18" ry="5" fill="#fff"/>
<path d="M104 62H196L204 118H96Z" fill="#8b5cf6" fill-opacity=".22"/>
<rect x="80" y="118" width="140" height="10" fill="#dff0ff" stroke="#9aa8bb"/>${chrome}
<rect x="94" y="140" width="112" height="162" rx="10" style="fill:var(--metal)"/>
<rect x="102" y="146" width="96" height="150" rx="6" fill="#ffffff" fill-opacity=".16"/>
<path d="M108 128H192L160 322H140Z" fill="#8b5cf6" fill-opacity=".28"/>
<g class="beam"><path d="M128 66V118M150 66V118M172 66V118M132 132L146 318M150 132V318M168 132L154 318"/></g>
${lenses}
<ellipse cx="150" cy="330" rx="92" ry="12" fill="url(#mw)" stroke="#8a99b0"/>
<ellipse cx="150" cy="328" rx="12" ry="3.5" fill="#ff5a1f"/>
<rect x="50" y="344" width="200" height="26" rx="6" style="fill:var(--metal)"/>
<rect x="50" y="344" width="200" height="6" rx="3" fill="#ffffff" fill-opacity=".25"/>
<path d="M78 392H222" stroke="#2f5bea" stroke-width="4" stroke-linecap="round"/><path d="M70 392l12-8v16zM230 392l-12-8v16z" fill="#2f5bea"/>
${label(38, 1, 'Light', 212)}${label(123, 2, 'Stencil', 222)}${label(222, 3, 'Lenses', 208)}${label(330, 0, 'Wafer', 244)}${label(364, 4, 'Moving table', 252)}`;
}

// 2. Print a whole wafer, field by field (viewBox 320 x 320, 300 mm wafer).
{
  const C = 160, R = 148, s = (2 * R) / 300, fw = 26 * s, fh = 33 * s;
  const cols = Math.ceil(2 * R / fw) + 1, rows = Math.ceil(2 * R / fh) + 1;
  const x0 = C - cols * fw / 2, y0 = C - rows * fh / 2;
  const fields = [];
  for (let r = 0; r < rows; r++) {
    const line = [];
    for (let c = 0; c < cols; c++) {
      const x = x0 + c * fw, y = y0 + r * fh;
      if (Math.hypot(x + fw / 2 - C, y + fh / 2 - C) < R - 4) line.push([x, y]);
    }
    if (r % 2) line.reverse();
    fields.push(...line);
  }
  const svg = $('wafer');
  svg.innerHTML = `<defs><linearGradient id="ww" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#cfd9ff"/><stop offset=".3" stop-color="#f3cdfb"/><stop offset=".55" stop-color="#c9f7ec"/><stop offset=".8" stop-color="#fff0b8"/><stop offset="1" stop-color="#b9c7f2"/></linearGradient><clipPath id="wc"><circle cx="${C}" cy="${C}" r="${R}"/></clipPath></defs>
<circle cx="${C}" cy="${C}" r="${R + 6}" fill="url(#ww)" stroke="#8a99b0" stroke-width="1.5"/>
<g clip-path="url(#wc)">${fields.map(([x, y], i) => `<rect id="f${i}" x="${(x + 1).toFixed(1)}" y="${(y + 1).toFixed(1)}" width="${(fw - 2).toFixed(1)}" height="${(fh - 2).toFixed(1)}" rx="2" fill="#3b4aa8" fill-opacity=".14" stroke="#3b4aa8" stroke-opacity=".35"/>`).join('')}</g>
<rect id="spot" width="${fw + 4}" height="${fh + 4}" rx="4" fill="#8b5cf6" fill-opacity=".45" stroke="#8b5cf6" stroke-width="2" visibility="hidden"/>
<path d="M${C - 5} ${C + R + 4}l5-7 5 7" fill="none" stroke="#5f6e86" stroke-width="2"/>`;
  $('total').textContent = fields.length;
  let done = 0, timer = 0;
  const spot = $('spot');
  const paint = i => { const f = $('f' + i); f.setAttribute('fill', '#ff5a1f'); f.setAttribute('fill-opacity', '.85'); f.setAttribute('stroke', '#fff'); };
  const show = () => {
    $('done').textContent = done;
    $('print').disabled = done === fields.length || timer !== 0;
    if (timer && done < fields.length) {
      const [x, y] = fields[done];
      spot.setAttribute('x', x - 2); spot.setAttribute('y', y - 2); spot.setAttribute('visibility', 'visible');
    } else spot.setAttribute('visibility', 'hidden');
  };
  const stop = () => { clearInterval(timer); timer = 0; show(); };
  const step = () => { if (done >= fields.length) return stop(); paint(done++); show(); };
  $('print').addEventListener('click', () => {
    if (still) { while (done < fields.length) paint(done++); return show(); }
    timer = setInterval(step, 110); show();
  });
  $('reset').addEventListener('click', () => {
    stop();
    for (let i = 0; i < fields.length; i++) { const f = $('f' + i); f.setAttribute('fill', '#3b4aa8'); f.setAttribute('fill-opacity', '.14'); f.setAttribute('stroke', '#3b4aa8'); }
    done = 0; show();
  });
  // Open mid-print: the first rows are already done.
  while (done < Math.round(fields.length / 4)) paint(done++);
  show();
}

// 3. Thinner light draws thinner lines (a box 700 nm wide).
{
  const LIGHTS = [
    {id: 'lamp', name: 'Lamp light', nm: 365, line: 350, made: 'Made by a very bright mercury lamp. Chips of the late 1980s and 1990s were printed this way, and some simple layers still are.', like: 'drawing with a fat marker.', wow: 'its lines were already more than a hundred times thinner than a hair.'},
    {id: 'duv', name: 'Deep ultraviolet', nm: 193, line: 40, made: 'Made by a laser filled with argon and fluorine gas. It prints many layers of almost every chip made today. With the water-drop trick it draws its finest lines.', like: 'swapping the marker for a sharp pencil.', wow: 'with clever tricks it draws lines about five times thinner than its own wave.'},
    {id: 'euv', name: 'Extreme ultraviolet', nm: 13.5, line: 13, made: 'Made by hitting tiny drops of melted tin with a laser, up to 50,000 times a second. Air and glass swallow this light, so the machine works in a vacuum and uses mirrors instead of lenses. It prints the tiniest layers of the newest chips.', like: 'drawing with the tip of a needle.', wow: 'the machine is about as big as a bus, and it travels to the factory in about 40 shipping containers.'}
  ];
  const svg = $('lsvg');
  let cur = 1;
  $('lights').innerHTML = LIGHTS.map((l, i) => `<button type="button" id="light-${l.id}" aria-pressed="${i === cur}">${l.name}</button>`).join('');
  const draw = () => {
    const W = svg.clientWidth, H = svg.clientHeight; if (!W || !H) return;
    svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
    const l = LIGHTS[cur], k = W / 700, mid = H * 0.25, amp = H * 0.11;
    let d = `M0 ${mid}`;
    for (let x = 0; x <= W; x += 1) d += `L${x} ${(mid - amp * Math.sin(2 * Math.PI * x / (l.nm * k))).toFixed(1)}`;
    const lw = l.line * k, n = Math.floor(700 / (2 * l.line)), span = (2 * n - 1) * lw, off = (W - span) / 2;
    let bars = '';
    for (let i = 0; i < n; i++) bars += `<rect x="${(off + 2 * i * lw).toFixed(1)}" y="${(H * 0.52).toFixed(1)}" width="${lw.toFixed(2)}" height="${(H * 0.38).toFixed(1)}" fill="#2f5bea"/>`;
    svg.innerHTML = `<path d="${d}" fill="none" stroke="#8b5cf6" stroke-width="3"/><line x1="0" y1="${H * 0.46}" x2="${W}" y2="${H * 0.46}" style="stroke:var(--line)" stroke-width="2"/>${bars}`;
  };
  const pick = i => {
    cur = i;
    const l = LIGHTS[i];
    document.querySelectorAll('#lights button').forEach((b, n) => b.setAttribute('aria-pressed', n === i ? 'true' : 'false'));
    const n = Math.floor(700 / (2 * l.line));
    $('ltxt').innerHTML = `<h3>${l.name}</h3><dl class="kfacts"><dt>One wave</dt><dd>${l.nm} nanometres</dd><dt>Thinnest lines</dt><dd>about ${l.line} nanometres, so ${n} ${n === 1 ? 'line fits' : 'lines fit'} in the box</dd></dl><p>${l.made}</p><p class="like"><b>It's like</b> ${l.like}</p><p class="wow"><b>Wow:</b> ${l.wow}</p>`;
    draw();
  };
  $('lights').addEventListener('click', e => { const b = e.target.closest('button'); if (b) pick([...b.parentNode.children].indexOf(b)); });
  const lightObs = new ResizeObserver(draw); lightObs.observe(svg);
  pick(cur);
}

// 4. Line up every layer (viewBox 600 x 250).
{
  const X = [150, 300, 450], svg = $('gsvg'), input = $('nudge');
  const render = () => {
    const v = Number(input.value), dx = v * 2, ok = Math.abs(v) <= 1;
    svg.innerHTML = `<rect x="0" y="160" width="600" height="90" fill="#8d9bb3"/><rect x="0" y="160" width="600" height="6" fill="#b4c0d2"/>
${X.map(x => `<circle cx="${x}" cy="160" r="16" fill="#ff5a1f" stroke="${ok ? '#fff' : 'none'}" stroke-width="4"/>`).join('')}
<g transform="translate(${dx} 0)"><rect x="110" y="30" width="380" height="22" rx="4" fill="#e08a3c"/>${X.map(x => `<rect x="${x - 12}" y="40" width="24" height="${ok ? 120 : 112}" fill="#e08a3c"/>`).join('')}</g>
`;
    $('verdict').textContent = ok ? 'Lined up! Every wire touches its dot, so electricity can flow.'
      : Math.abs(v) <= 6 ? 'Close, but the wires only touch the edges of the dots. Keep going.'
      : 'Not lined up: the wires miss their dots, so this chip would not work.';
  };
  input.addEventListener('input', render);
  render();
}
}
