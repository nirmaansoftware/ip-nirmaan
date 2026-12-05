// Draws the atom pictures in step 4 and the chip-covered wafer in the closing
// band. Runs at the end of the body, so every target element exists.
{
  let s = 7;
  const rnd = () => (s = s * 16807 % 2147483647) / 2147483647;
  const col = ['#ff7a2e', '#ffb347', '#ffd34a'];
  let j = '';
  for (let i = 0; i < 28; i++) j += `<circle cx="${(10 + rnd() * 130).toFixed(1)}" cy="${(10 + rnd() * 80).toFixed(1)}" r="5" fill="${col[i % 3]}"/>`;
  document.getElementById('jumble').innerHTML = j;
  let n = '';
  for (let r = 0; r < 5; r++) for (let c = 0; c < 8; c++) n += `<circle cx="${15 + c * 17.5 + (r % 2) * 8}" cy="${14 + r * 18}" r="5" fill="#7f90a8"/>`;
  document.getElementById('neat').innerHTML = n;

  const C = 150, R = 130, sz = 22;
  let g = `<circle cx="${C}" cy="${C}" r="${R + 8}" fill="url(#gWafer)" stroke="#dbe4ff" stroke-width="2"/>`;
  let lit = null;
  for (let y = C - R; y < C + R; y += sz) for (let x = C - R; x < C + R; x += sz) {
    const far = Math.max(Math.hypot(x - C, y - C), Math.hypot(x + sz - C, y - C), Math.hypot(x - C, y + sz - C), Math.hypot(x + sz - C, y + sz - C));
    if (far > R) continue;
    g += `<rect x="${x + 1.5}" y="${y + 1.5}" width="${sz - 3}" height="${sz - 3}" rx="2" fill="#3b4aa8" fill-opacity=".18" stroke="#3b4aa8" stroke-opacity=".35"/>`;
    if (!lit && x > C + 20 && y < C - 40) lit = [x, y];
  }
  if (lit) g += `<rect x="${lit[0] + 6}" y="${lit[1] - 14}" width="${sz + 6}" height="${sz + 6}" rx="3" fill="#ff5a1f" stroke="#fff" stroke-width="2.5"/><path d="M${lit[0] + 12} ${lit[1] - 8}h${sz - 6}v${sz - 6}h-${sz - 6}z" fill="none" stroke="#ffd34a" stroke-width="1.5"/>`;
  g += `<path d="M60 90A110 110 0 0 1 120 34" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".8"/>`;
  document.getElementById('chips').innerHTML = g;
}
