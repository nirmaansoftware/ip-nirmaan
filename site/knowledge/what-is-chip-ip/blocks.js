// Build a chip from blocks. The page ships with every block on the die; this
// shows the tray, empties the chip on request, and snaps a block back on when
// its button is pressed. The readout reads each block's facts from the list in
// "Eight kinds of blocks", so the picture never says anything the page does not.
{
const $ = id => document.getElementById(id);
const tray = $('tray'), empty = $('empty'), out = $('readout');
const buttons = [...tray.querySelectorAll('button[data-k]')];
const total = buttons.length;
const fact = (k, part) => document.querySelector(`#kindlist li[data-k="${k}"] .${part}`).textContent;
const isOn = b => b.getAttribute('aria-pressed') === 'true';
const count = () => buttons.filter(isOn).length;
const tally = n => n === total
  ? `All ${total} blocks are on: a whole chip, built from ready-made blocks.`
  : `${n} of ${total} blocks on the chip.`;

function place(b, on) {
  b.setAttribute('aria-pressed', String(on));
  $('t-' + b.dataset.k).classList.toggle('off', !on);
}
function markNew(k) {
  document.querySelectorAll('#chip .tile.new').forEach(t => t.classList.remove('new'));
  if (k) $('t-' + k).classList.add('new');
}

empty.addEventListener('click', () => {
  buttons.forEach(b => place(b, false));
  markNew(null);
  out.textContent = 'The chip is empty. Press a block in the tray to snap it onto the chip.';
});

buttons.forEach(b => b.addEventListener('click', () => {
  const on = !isOn(b), k = b.dataset.k, name = b.textContent;
  place(b, on);
  markNew(on ? k : null);
  const n = count();
  out.textContent = on
    ? `${name} is on the chip. ${fact(k, 'what')} ${fact(k, 'form')} ${fact(k, 'who')} ${tally(n)}`
    : `${name} is back in the tray. ${tally(n)}`;
}));

$('play').hidden = false;
out.textContent = 'All eight blocks are on the chip. Press Empty the chip, then put them back one at a time.';
}
