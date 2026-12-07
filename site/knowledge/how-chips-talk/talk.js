// Send a packet: Back and Next walk packet 7 from chip A to chip B, one step at a time.
// "Flip one bit on the way" switches to the story where noise damages one bit, the
// check code catches it and chip B asks again. The readout copies each step from the
// lists on the page, so the picture never says anything the page does not.
{
const $ = id => document.getElementById(id);
const out = $('readout'), back = $('back'), next = $('next'), flip = $('flip');
const steps = id => [...document.querySelectorAll(`#${id} li`)].map(li => li.textContent.trim());
const OK = '4 ones: match', BAD = '3 ones: wrong', GOT = 'Got it, packet 7';
const STORY = {
  ok: [{ p: 'a' }, { p: 'm' }, { p: 'b', c: OK }, { p: 'b', c: OK, r: GOT }],
  bad: [{ p: 'a' }, { p: 'm', f: 1, n: 1 }, { p: 'b', f: 1, c: BAD }, { p: 'b', f: 1, c: BAD, r: 'Send packet 7 again' },
    { p: 'a' }, { p: 'b', c: OK, r: GOT }],
};
const LINES = { ok: steps('trip-ok'), bad: steps('trip-bad') };
let story = 'ok', at = -1;

const draw = s => {
  document.querySelectorAll('.pk').forEach(g => {
    g.classList.toggle('at-a', s.p === 'a');
    g.classList.toggle('at-b', s.p === 'b');
  });
  document.querySelectorAll('.bit[data-flip]').forEach(g => {
    g.classList.toggle('bad', !!s.f);
    g.querySelector('text').textContent = s.f ? '0' : '1';
  });
  document.querySelectorAll('.noise-g').forEach(g => g.classList.toggle('off', !s.n));
  document.querySelectorAll('.ck').forEach(t => { t.textContent = s.c || ''; });
  document.querySelectorAll('.rp').forEach(g => g.classList.toggle('off', !s.r));
  document.querySelectorAll('.rt').forEach(t => { t.textContent = s.r || ''; });
};

const show = i => {
  const list = STORY[story];
  at = Math.max(0, Math.min(list.length - 1, i));
  draw(list[at]);
  out.textContent = `Step ${at + 1} of ${list.length}. ${LINES[story][at]}`;
  back.disabled = at === 0;
  next.disabled = at === list.length - 1;
};

back.disabled = true;
back.addEventListener('click', () => show(at - 1));
next.addEventListener('click', () => show(at + 1));
flip.addEventListener('click', () => {
  story = story === 'ok' ? 'bad' : 'ok';
  flip.setAttribute('aria-pressed', String(story === 'bad'));
  show(0);
});
}
