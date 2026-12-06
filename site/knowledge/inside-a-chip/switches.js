// Two switches and a lamp. The page ships with switch A on and switch B off,
// drawn in both circuits; this shows the switch buttons, redraws both circuits
// when one is pressed, and says which lamp is lit and why. The second part
// does the same for the two-bit adder in "Gates can add". Every case is also
// in the page's tables, so the picture never says anything the page does not.
{
const $ = id => document.getElementById(id);
const isOn = b => b.getAttribute('aria-pressed') === 'true';
const word = v => (v ? 'on' : 'off');
const flip = (b, draw) => b.addEventListener('click', () => {
  b.setAttribute('aria-pressed', String(!isOn(b)));
  draw();
});

const pic = $('pic'), out = $('readout'), sa = $('swa'), sb = $('swb');
const base = pic.getAttribute('aria-label').split(' As drawn,')[0];

function circuits() {
  const a = isOn(sa), b = isOn(sb), and = a && b, or = a || b;
  pic.classList.toggle('a', a);
  pic.classList.toggle('b', b);
  pic.classList.toggle('andlit', and);
  pic.classList.toggle('orlit', or);
  const state = `switch A is ${word(a)} and switch B is ${word(b)}.`;
  pic.setAttribute('aria-label', `${base} Now ${state} The AND lamp is ${and ? 'lit' : 'dark'} and the OR lamp is ${or ? 'lit' : 'dark'}.`);
  out.textContent = `S${state.slice(1)} The AND lamp is ${and
    ? 'lit, because both switches are on'
    : 'dark, because it needs both switches on'}. The OR lamp is ${or
    ? 'lit, because at least one switch is on'
    : 'dark, because neither switch is on'}.`;
}

const x = $('bitx'), y = $('bity'), sum = $('addout');
const names = ['zero', 'one', 'two'];

function adder() {
  const p = isOn(x) ? 1 : 0, q = isOn(y) ? 1 : 0, c = p & q, s = p ^ q;
  sum.textContent = `First bit ${p}, second bit ${q}. Carry light ${word(c)}, sum light ${word(s)}. `
    + (c ? 'The answer is written 10, which means two.' : `The answer is ${names[p + q]}.`);
}

flip(sa, circuits);
flip(sb, circuits);
flip(x, adder);
flip(y, adder);
$('play').hidden = false;
$('addplay').hidden = false;
circuits();
adder();
}
