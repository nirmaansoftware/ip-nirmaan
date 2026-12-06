// Draws the India map with its pins, and the chip-printing stepper. Runs at
// the end of the body, so every target element exists.
{
// India outline: simplified from Natural Earth (public domain), Admin 0 Countries 1:10m,
// India point of view (ne_10m_admin_0_countries_ind). See NOTICE.
const INDIA = [[[78.92,33.39],[79.46,33.25],[79.33,32.99],[79.62,32.73],[79.44,32.53],[79.32,32.59],[78.94,32.35],[78.77,32.46],[78.74,32.63],[78.38,32.55],[78.46,32.23],[78.74,31.96],[78.67,31.77],[78.82,31.61],[78.7,31.51],[78.75,31.31],[78.92,31.27],[79.13,31.44],[79.4,31.02],[79.85,30.95],[80.22,30.73],[80.18,30.56],[80.6,30.46],[81.0,30.21],[80.87,30.2],[80.37,29.76],[80.39,29.6],[80.21,29.42],[80.26,29.2],[80.04,28.84],[80.33,28.63],[80.49,28.56],[80.56,28.68],[81.17,28.36],[81.3,28.13],[81.4,28.16],[81.86,27.85],[82.03,27.91],[82.4,27.68],[82.68,27.69],[82.75,27.49],[83.13,27.44],[83.28,27.33],[83.39,27.47],[83.85,27.35],[83.83,27.43],[84.12,27.51],[84.29,27.38],[84.61,27.31],[84.64,27.03],[85.29,26.74],[85.61,26.85],[85.83,26.57],[86.01,26.65],[86.28,26.61],[86.71,26.41],[87.04,26.58],[87.11,26.4],[87.3,26.35],[87.87,26.46],[88.01,26.37],[88.17,26.74],[87.97,27.11],[88.16,27.77],[88.1,27.93],[88.59,28.11],[88.8,28.01],[88.86,27.86],[88.74,27.53],[88.89,27.32],[88.73,27.15],[88.85,26.95],[89.1,26.82],[89.34,26.85],[89.81,26.7],[90.35,26.9],[90.72,26.77],[91.3,26.77],[91.42,26.87],[91.88,26.8],[91.89,26.88],[92.07,26.89],[91.99,27.12],[92.09,27.29],[91.98,27.47],[91.6,27.53],[91.64,27.78],[91.56,27.85],[91.95,27.72],[92.24,27.87],[92.3,27.79],[92.57,27.85],[92.74,27.99],[92.64,28.06],[92.68,28.13],[93.21,28.34],[93.32,28.6],[93.93,28.68],[93.99,28.84],[94.35,29.02],[94.29,29.15],[94.6,29.32],[94.78,29.17],[95.37,29.04],[95.49,29.07],[95.56,29.25],[95.72,29.22],[95.8,29.35],[96.14,29.37],[96.24,29.24],[96.35,29.27],[96.17,29.11],[96.2,28.94],[96.46,28.99],[96.6,28.71],[96.3,28.42],[97.12,28.37],[97.32,28.22],[97.36,27.99],[97.33,27.89],[97.22,27.9],[96.86,27.6],[97.12,27.09],[96.87,27.17],[96.71,27.36],[96.14,27.26],[95.41,26.7],[95.12,26.61],[95.04,26.29],[95.15,26.05],[95.0,25.92],[95.01,25.74],[94.61,25.39],[94.55,25.2],[94.71,25.03],[94.3,24.33],[94.13,23.86],[93.71,24.01],[93.46,23.96],[93.31,24.06],[93.43,23.68],[93.37,23.13],[93.27,23.01],[93.14,23.03],[93.18,22.88],[93.07,22.69],[93.17,22.26],[93.02,22.2],[92.98,22.0],[92.88,21.96],[92.68,22.15],[92.58,21.98],[92.26,23.71],[92.02,23.64],[91.92,23.72],[91.94,23.5],[91.74,23.27],[91.8,23.09],[91.59,22.94],[91.39,23.26],[91.37,23.06],[91.31,23.1],[91.14,23.63],[91.36,24.1],[91.58,24.1],[91.73,24.23],[91.88,24.16],[91.9,24.34],[92.11,24.41],[92.22,24.89],[92.38,24.84],[92.48,24.93],[92.03,25.18],[90.36,25.15],[89.82,25.28],[89.83,25.98],[89.65,26.22],[89.54,25.96],[89.34,26.0],[89.12,26.15],[89.04,26.38],[88.89,26.39],[89.02,26.23],[88.66,26.26],[88.66,26.42],[88.37,26.61],[88.32,26.47],[88.46,26.45],[88.5,26.35],[88.16,26.14],[88.09,25.83],[88.26,25.79],[88.53,25.5],[88.77,25.5],[88.84,25.33],[88.98,25.28],[88.92,25.17],[88.44,25.19],[88.32,24.87],[88.11,24.92],[88.02,24.65],[88.11,24.5],[88.48,24.32],[88.74,24.29],[88.71,23.93],[88.58,23.86],[88.54,23.65],[88.77,23.49],[88.7,23.25],[88.96,23.2],[88.84,22.98],[88.94,22.85],[88.93,22.55],[89.08,22.15],[89.06,21.94],[88.91,21.97],[89.08,21.62],[88.89,21.65],[88.86,21.77],[88.86,21.64],[88.81,21.69],[88.79,21.57],[88.71,21.58],[88.76,22.13],[88.63,21.95],[88.66,22.21],[88.57,21.56],[88.49,21.56],[88.5,21.95],[88.46,21.62],[88.33,21.72],[88.31,21.61],[88.26,21.8],[88.25,21.55],[88.15,21.96],[88.2,22.17],[88.01,22.24],[87.91,22.42],[87.97,22.24],[88.16,22.09],[87.83,21.73],[87.2,21.55],[86.92,21.33],[86.84,21.08],[86.97,20.81],[86.88,20.78],[87.04,20.7],[86.75,20.49],[86.72,20.37],[86.81,20.42],[86.69,20.29],[86.75,20.31],[86.5,20.18],[86.43,20.0],[86.15,20.14],[86.37,19.96],[86.27,19.91],[85.48,19.67],[85.43,19.7],[85.58,19.75],[85.57,19.88],[85.27,19.78],[85.12,19.48],[85.25,19.66],[85.39,19.69],[85.33,19.58],[85.58,19.69],[84.74,19.15],[84.74,19.03],[84.11,18.3],[83.45,17.92],[83.34,17.72],[83.25,17.72],[83.24,17.59],[82.37,17.11],[82.25,16.93],[82.31,16.85],[82.37,16.91],[82.31,16.58],[81.76,16.32],[81.26,16.33],[81.01,15.78],[80.91,15.85],[80.9,16.03],[80.81,15.72],[80.78,15.88],[80.67,15.91],[80.28,15.7],[80.05,15.09],[80.2,14.57],[80.17,14.34],[80.05,14.21],[80.14,14.23],[80.31,13.44],[80.14,13.73],[80.14,13.62],[80.09,13.69],[80.05,13.62],[80.33,13.43],[80.33,13.2],[80.18,12.53],[79.94,12.22],[79.79,11.77],[79.82,11.38],[79.68,11.3],[79.83,11.34],[79.86,10.29],[79.59,10.34],[79.29,10.25],[79.28,10.04],[78.91,9.47],[79.07,9.3],[79.34,9.32],[79.45,9.16],[78.99,9.28],[78.41,9.1],[78.18,8.88],[78.06,8.36],[77.51,8.08],[77.0,8.37],[76.54,8.91],[76.67,9.01],[76.53,8.95],[76.36,9.33],[76.24,9.95],[76.34,9.7],[76.36,9.82],[76.36,9.52],[76.5,9.53],[76.41,9.57],[76.39,9.84],[76.18,10.11],[76.24,10.24],[76.15,10.22],[75.74,11.37],[75.32,11.9],[75.39,11.97],[75.19,12.02],[74.83,12.82],[74.94,12.88],[74.82,12.86],[74.69,13.38],[74.67,13.63],[74.74,13.65],[74.5,14.03],[74.43,14.24],[74.51,14.25],[74.35,14.51],[74.43,14.48],[74.1,14.79],[74.24,14.88],[74.11,14.85],[73.91,15.08],[73.89,15.34],[73.78,15.41],[73.97,15.37],[73.74,15.57],[73.84,15.66],[73.72,15.63],[73.45,16.07],[73.49,16.19],[73.45,16.11],[73.3,16.53],[73.38,16.52],[73.37,16.61],[73.13,17.56],[73.2,17.59],[72.93,18.22],[72.94,18.29],[73.06,18.19],[73.07,18.27],[72.91,18.36],[72.91,18.52],[73.01,18.47],[72.86,18.68],[72.93,18.83],[73.0,18.73],[72.98,18.87],[72.9,18.89],[73.06,19.02],[72.99,19.0],[72.97,19.16],[72.82,18.9],[72.77,18.95],[72.79,19.31],[73.05,19.22],[72.76,19.38],[72.75,19.48],[72.88,19.53],[72.72,19.54],[72.73,19.78],[72.68,19.75],[72.65,19.85],[72.95,20.76],[72.9,20.87],[72.84,20.84],[72.89,20.98],[72.77,21.02],[72.85,21.05],[72.81,21.13],[72.62,21.11],[72.73,21.2],[72.56,21.39],[72.75,21.45],[72.58,21.42],[72.82,21.64],[73.13,21.76],[72.55,21.67],[72.57,21.85],[72.73,21.99],[72.54,21.91],[72.5,21.98],[72.58,22.19],[72.75,22.16],[72.92,22.27],[72.47,22.23],[72.4,22.37],[72.33,22.26],[72.15,22.28],[72.31,22.23],[72.31,22.08],[72.1,22.01],[72.03,21.94],[72.16,21.93],[72.17,21.84],[72.06,21.9],[72.1,21.84],[72.0,21.8],[72.17,21.79],[72.3,21.63],[72.1,21.21],[71.14,20.77],[70.74,20.72],[70.05,21.15],[68.94,22.3],[69.07,22.48],[69.07,22.4],[69.2,22.41],[69.21,22.27],[69.48,22.34],[69.52,22.45],[69.62,22.36],[69.73,22.48],[69.79,22.42],[70.18,22.56],[70.5,22.98],[70.5,23.1],[70.4,23.07],[70.39,22.94],[70.13,22.99],[69.72,22.75],[69.59,22.76],[68.87,23.02],[68.55,23.26],[68.61,23.33],[68.54,23.42],[68.42,23.45],[68.49,23.51],[68.41,23.49],[68.41,23.62],[68.82,23.88],[68.33,23.59],[68.14,23.61],[68.28,23.67],[68.16,23.76],[68.26,23.94],[68.72,23.97],[68.75,24.33],[68.84,24.24],[68.9,24.32],[69.97,24.17],[70.42,24.4],[70.56,24.42],[70.57,24.27],[70.76,24.23],[71.08,24.41],[70.95,24.58],[71.06,24.68],[70.65,25.4],[70.65,25.67],[70.25,25.71],[70.06,25.98],[70.16,26.53],[69.5,26.74],[69.53,27.13],[70.34,28.01],[70.53,28.02],[70.71,27.74],[70.83,27.7],[71.87,27.96],[71.91,28.14],[72.15,28.35],[72.35,28.77],[72.93,29.05],[73.37,29.93],[73.94,30.19],[73.85,30.37],[74.32,30.89],[74.66,31.08],[74.51,31.18],[74.62,31.46],[74.49,31.71],[74.55,31.83],[74.83,32.03],[75.29,32.15],[75.36,32.26],[75.02,32.47],[74.69,32.47],[74.67,32.84],[74.57,32.75],[74.35,32.77],[73.62,33.12],[73.64,33.54],[73.4,34.38],[73.44,34.52],[73.62,34.56],[73.74,34.78],[74.02,34.88],[74.12,35.11],[73.72,35.22],[73.77,35.52],[73.31,35.6],[73.13,35.72],[73.09,35.88],[72.52,35.9],[72.59,36.26],[72.98,36.47],[73.08,36.7],[73.88,36.71],[73.71,36.89],[74.04,36.82],[74.66,37.05],[74.87,36.91],[75.1,36.99],[75.35,36.92],[75.43,36.72],[75.73,36.72],[75.98,36.45],[76.72,36.16],[76.84,35.86],[77.47,35.65],[77.52,35.48],[78.1,35.54],[78.66,35.85],[79.13,35.84],[79.29,35.98],[79.74,35.8],[80.0,35.84],[80.29,35.61],[80.33,35.48],[80.05,34.67],[79.87,34.66],[79.7,34.52],[79.71,34.42],[79.52,34.43],[79.55,34.21],[79.41,34.02],[78.9,33.98],[79.01,33.63],[78.9,33.62],[78.92,33.39]],[[93.92,7.02],[93.83,6.75],[93.65,7.12],[93.81,7.24],[93.92,7.02]],[[92.59,10.77],[92.54,10.52],[92.38,10.53],[92.43,10.85],[92.53,10.9],[92.59,10.77]],[[93.05,13.28],[93.04,13.06],[92.94,13.07],[92.88,12.92],[92.96,12.86],[92.99,12.52],[92.85,12.43],[92.92,12.34],[92.76,12.08],[92.72,11.49],[92.52,11.86],[92.57,11.93],[92.62,11.87],[92.68,12.22],[92.79,12.21],[92.72,12.6],[92.85,13.34],[93.04,13.57],[93.08,13.4],[92.98,13.35],[93.05,13.28]]];
const PINS = [
  {k:'sand', n:1, lat:25.18, lon:81.62, t:'Shankargarh, Prayagraj (UP)', d:'very pure silica sand, used to make glass'},
  {k:'sand', n:2, lat:25.44, lon:75.64, t:'Bundi (Rajasthan)', d:'silica sand and quartz'},
  {k:'sand', n:3, lat:23.4, lon:69.9, t:'Kachchh (Gujarat)', d:'silica sand'},
  {k:'sand', n:4, lat:16.1, lon:73.7, t:'Sindhudurg (Maharashtra)', d:'silica sand near the coast'},
  {k:'sand', n:5, lat:9.68, lon:76.34, t:'Cherthala (Kerala)', d:'silica sand along the Kerala coast'},
  {k:'sand', n:6, lat:14.44, lon:79.99, t:'Nellore (Andhra Pradesh)', d:'quartz rock; Andhra mines a lot of quartzite'},
  {k:'sand', n:7, lat:25.0, lon:87.6, t:'Rajmahal hills (Jharkhand)', d:'silica sand'},
  {k:'coal', n:8, lat:23.8, lon:86.43, t:'Dhanbad (Jharkhand)', d:''},
  {k:'coal', n:9, lat:22.35, lon:82.68, t:'Korba (Chhattisgarh)', d:''},
  {k:'coal', n:10, lat:20.95, lon:85.23, t:'Talcher (Odisha)', d:''},
  {k:'solar', n:11, lat:21.0, lon:79.0, t:'Nagpur (Maharashtra)', d:'a big ingot and wafer plant being built'},
  {k:'solar', n:12, lat:15.83, lon:78.04, t:'Kurnool (Andhra Pradesh)', d:'a big ingot and wafer plant is planned here'},
  {k:'chip', n:13, lat:22.25, lon:72.19, t:'Dholera (Gujarat)', d:'Tata’s big chip factory, being built'},
  {k:'chip', n:14, lat:30.7, lon:76.72, t:'Mohali (Punjab)', d:'SCL, a government lab that makes chips'},
  {k:'chip', n:15, lat:26.12, lon:92.2, t:'Jagiroad (Assam)', d:'Tata plant that packs chips into cases'}
];
const KINDS = [
  {k:'sand', h:'Sand and quartz', sub:''},
  {k:'coal', h:'Coal for the furnace', sub:'Carbon that pulls oxygen out of quartz.'},
  {k:'solar', h:'Solar wafer factories', sub:'They grow ingots and slice wafers for solar panels.'},
  {k:'chip', h:'Chip factories', sub:''}
];
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
document.getElementById('keys').innerHTML = KINDS.map(g => `<div class="key"><h3><span class="pin p-${g.k}"></span>${g.h}</h3>${g.sub ? `<p style="margin:0 0 6px;font-size:15px;color:var(--soft)">${g.sub}</p>` : ''}<ol>${PINS.filter(p => p.k === g.k).map(p => `<li><span class="pin p-${p.k}">${p.n}</span><div><b>${esc(p.t)}</b>${p.d ? `<br><span>${esc(p.d)}</span>` : ''}</div></li>`).join('')}</ol></div>`).join('');

const map = document.getElementById('india');
const COS = Math.cos(22 * Math.PI / 180), LON0 = 67.6, LON1 = 97.8, LAT0 = 6.4, LAT1 = 37.4;
const drawMap = () => {
  const W = map.clientWidth, H = map.clientHeight; if (!W || !H) return;
  const pad = 18, k = Math.min((W - 2 * pad) / ((LON1 - LON0) * COS), (H - 2 * pad) / (LAT1 - LAT0));
  const ox = (W - (LON1 - LON0) * COS * k) / 2, oy = (H - (LAT1 - LAT0) * k) / 2;
  const P = (lon, lat) => [ox + (lon - LON0) * COS * k, oy + (LAT1 - lat) * k];
  const d = INDIA.map(r => r.map(([x, y], i) => (i ? 'L' : 'M') + P(x, y).map(v => v.toFixed(1)).join(' ')).join('') + 'Z').join('');
  const r = 12;
  const pin = p => {
    const [x, y] = P(p.lon, p.lat);
    const sh = {sand:`<circle cx="${x}" cy="${y}" r="${r}" fill="#ffc928" stroke="#b8860b" stroke-width="2"/>`, coal:`<rect x="${x - r}" y="${y - r}" width="${2 * r}" height="${2 * r}" rx="5" fill="#26252e"/>`, solar:`<rect x="${x - r}" y="${y - r}" width="${2 * r}" height="${2 * r}" rx="5" fill="#c9d3e0" stroke="#7f90a8" stroke-width="2"/>`, chip:`<circle cx="${x}" cy="${y}" r="${r}" fill="#2f5bea"/>`}[p.k];
    const fg = p.k === 'coal' || p.k === 'chip' ? '#fff' : '#1d1a2b';
    return `<g>${sh}<text x="${x}" y="${y + 4.5}" text-anchor="middle" font-size="13" font-weight="800" font-family="Hanken Grotesk,sans-serif" fill="${fg}">${p.n}</text></g>`;
  };
  map.innerHTML = `<path d="${d}" fill="var(--land)" stroke="var(--edge)" stroke-width="1.5" stroke-linejoin="round"/>` + PINS.map(pin).join('');
};
const mapObs = new ResizeObserver(drawMap); mapObs.observe(map);

const OPEN = [[110, 180], [265, 335], [420, 490]];
const L = {si:'#8d9bb3', ox:'#9fe3d6', re:'#ff9fc0', ex:'#ffe0ec', cu:'#e08a3c', dp:'#ffb347', uv:'#8b5cf6'};
const LEG = [['si', 'Silicon wafer'], ['ox', 'Thin glass layer'], ['re', 'Light-sensitive goo'], ['dp', 'Seasoned silicon'], ['cu', 'Copper wires']];
const STEPS = [
  {h:'Start with a mirror wafer', p:'Here is our slice of the shiny wafer from part 1. Right now it’s just pure silicon.', like:'a blank sheet of paper before you draw.', wow:'all the printing happens in a clean room, in bunny suits, under yellow lights that don’t disturb the goo.', has:['si']},
  {h:'Grow a thin glass coat', p:'The wafer is baked in an oven with oxygen at about 1,000 °C. Its top turns into a very thin layer of glass (silicon dioxide).', like:'a raincoat that protects the silicon underneath.', wow:'this glass layer can be thinner than a soap bubble.', has:['si','ox']},
  {h:'Spin on light-sensitive goo', p:'A drop of special goo called <b>photoresist</b> lands in the middle. The wafer spins very fast, and the goo spreads into a super-thin, even layer.', like:'spinning pizza dough until it’s flat and even.', wow:'the wafer spins thousands of times a minute.', has:['si','ox','re']},
  {h:'Shine light through a stencil', p:'A giant machine shines ultraviolet light through a stencil called a <b>mask</b>. Lenses shrink the pattern until it’s tiny. Wherever light lands, the goo changes.', like:'wearing a sticker on a sunny day: the sticker’s shape stays pale on your skin.', wow:'the newest machines make their light by hitting tiny drops of tin with a laser, about 50,000 times a second.', has:['si','ox','re']},
  {h:'Wash away the lit goo', p:'A liquid washes off only the goo that got light. Now the stencil’s pattern is copied onto the wafer.', like:'a photo slowly appearing in a darkroom.', wow:'the smallest lines are thousands of times thinner than a hair.', has:['si','ox','re']},
  {h:'Carve through the openings', p:'Glowing gas called <b>plasma</b> eats away the glass wherever the goo is gone. The goo protects everything else.', like:'spraying through a stencil, except this spray removes instead of paints.', wow:'plasma is the same state of matter as lightning and the Sun.', has:['si','ox','re']},
  {h:'Add a pinch of seasoning', p:'A machine fires atoms of <b>boron</b> or <b>phosphorus</b> into the open spots. These seasoned spots become parts of tiny on-off switches called <b>transistors</b>.', like:'sprinkling salt only where the stencil has holes.', wow:'a phone chip can have billions of these switches.', has:['si','ox','re','dp']},
  {h:'Lay down copper wires', p:'The leftover goo is cleaned off. Copper fills the openings and is polished flat, making wires that connect the switches. Then the whole loop starts again for the next layer.', like:'building roads between houses so they can talk to each other.', wow:'a chip’s wires, laid end to end, can be kilometres long.', has:['si','ox','dp','cu']}
];
const xs = document.getElementById('xsec');
const inOpen = x => OPEN.some(([a, b]) => x >= a && x < b);
const segs = (y, h, fill, gaps) => {
  if (!gaps) return `<rect x="0" y="${y}" width="600" height="${h}" fill="${fill}"/>`;
  let out = '', x = 0;
  for (const [a, b] of OPEN) { out += `<rect x="${x}" y="${y}" width="${a - x}" height="${h}" fill="${fill}"/>`; x = b; }
  return out + `<rect x="${x}" y="${y}" width="${600 - x}" height="${h}" fill="${fill}"/>`;
};
const render = i => {
  const SI = 235, OXH = 18, REH = 26, OXY = SI - OXH, REY = OXY - REH;
  let g = `<rect x="0" y="${SI}" width="600" height="${345 - SI}" fill="${L.si}"/><rect x="0" y="${SI}" width="600" height="6" fill="#b4c0d2"/>`;
  g += `<g fill="#7a879d">${Array.from({length: 40}, (_, n) => `<circle cx="${8 + (n % 20) * 30 + (n > 19 ? 15 : 0)}" cy="${n > 19 ? 310 : 280}" r="4"/>`).join('')}</g>`;
  if (i >= 6) g += OPEN.map(([a, b]) => `<rect x="${a - 6}" y="${SI}" width="${b - a + 12}" height="38" rx="14" fill="${L.dp}"/>`).join('');
  if (i >= 1) g += segs(OXY, OXH, L.ox, i >= 5);
  if (i >= 7) g += OPEN.map(([a, b]) => `<rect x="${a}" y="${OXY}" width="${b - a}" height="${OXH}" fill="${L.cu}"/>`).join('') + `<rect x="${OPEN[0][0]}" y="${OXY - 16}" width="${OPEN[1][1] - OPEN[0][0]}" height="16" rx="3" fill="${L.cu}"/><rect x="${OPEN[2][0]}" y="${OXY - 16}" width="${OPEN[2][1] - OPEN[2][0]}" height="16" rx="3" fill="${L.cu}"/>`;
  if (i >= 2 && i <= 6) g += segs(REY, REH, L.re, i >= 4);
  if (i === 3) g += OPEN.map(([a, b]) => `<rect x="${a}" y="${REY}" width="${b - a}" height="${REH}" fill="${L.ex}"/>`).join('');
  if (i === 2) g += `<path d="M300 40q-12 22 0 30q12-8 0-30z" fill="${L.re}"/><path d="M220 120a80 18 0 0 0 160 0" fill="none" stroke="var(--ink)" stroke-width="3" stroke-linecap="round"/><path d="M372 110l12 10-15 5z" fill="var(--ink)"/>`;
  if (i === 3) {
    g += `<rect x="200" y="8" width="200" height="26" rx="13" fill="#ffd34a"/>`;
    g += OPEN.map(([a, b]) => `<path d="M${a} 100L${b} 100L${b} ${REY}L${a} ${REY}Z" fill="${L.uv}" opacity=".35"/>`).join('');
    g += `<path d="M230 34L${OPEN[0][0]} 100H${OPEN[2][1]}L370 34Z" fill="${L.uv}" opacity=".18"/>`;
    let m = '', x = 30;
    for (const [a, b] of OPEN) { m += `<rect x="${x}" y="88" width="${a - x}" height="14" fill="#3b3f55"/>`; x = b; }
    g += m + `<rect x="${x}" y="88" width="${570 - x}" height="14" fill="#3b3f55"/>`;
  }
  if (i === 5) g += OPEN.map(([a, b]) => [0, 1, 2, 3].map(n => `<circle cx="${a + 12 + n * (b - a - 24) / 3}" cy="${REY - 30 - (n % 2) * 26}" r="5" fill="#ff7ab6"/>`).join('')).join('') + `<path d="M150 70h300" stroke="#ff7ab6" stroke-width="10" stroke-linecap="round" opacity=".5"/>`;
  if (i === 6) g += OPEN.map(([a, b]) => [0, 1, 2].map(n => { const x = a + 14 + n * (b - a - 28) / 2; return `<path d="M${x} ${REY - 90}V${REY - 22}" stroke="${L.hot || '#ff5a1f'}" stroke-width="3"/><path d="M${x - 6} ${REY - 28}l6 12l6-12z" fill="#ff5a1f"/><circle cx="${x}" cy="${REY - 96}" r="6" fill="#ff5a1f"/>`; }).join('')).join('');
  xs.innerHTML = g;
  const s = STEPS[i];
  document.getElementById('legend').innerHTML = LEG.map(([k, t]) => `<span class="${s.has.includes(k) ? '' : 'off'}"><i style="background:${L[k]}"></i>${t}</span>`).join('');
  document.getElementById('steptxt').innerHTML = `<h3>${i + 1}. ${s.h}</h3><p>${s.p}</p><p class="like"><b>It’s like</b> ${s.like}</p><p class="wow"><b>Wow:</b> ${s.wow}</p>`;
  document.querySelectorAll('#dots button').forEach((b, n) => b.setAttribute('aria-current', n === i ? 'step' : 'false'));
  document.getElementById('prev').disabled = i === 0;
  document.getElementById('next').disabled = i === STEPS.length - 1;
  cur = i;
};
let cur = 0;
document.getElementById('dots').innerHTML = STEPS.map((s, n) => `<button type="button" id="step-${n + 1}" aria-label="Step ${n + 1}: ${s.h}">${n + 1}</button>`).join('');
document.getElementById('dots').addEventListener('click', e => { const b = e.target.closest('button'); if (b) render([...b.parentNode.children].indexOf(b)); });
document.getElementById('prev').addEventListener('click', () => render(Math.max(0, cur - 1)));
document.getElementById('next').addEventListener('click', () => render(Math.min(STEPS.length - 1, cur + 1)));
document.getElementById('print').addEventListener('keydown', e => { if (e.key === 'ArrowRight') render(Math.min(STEPS.length - 1, cur + 1)); if (e.key === 'ArrowLeft') render(Math.max(0, cur - 1)); });
render(3);
}
