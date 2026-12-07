// Knowledge kit v1, stepper. Needs core.js first. Back and Next, the arrow keys, Home and End,
// or a tap on a part of the picture walk through the steps, which are the items of the list
// marked data-kit-steps. Every [data-kit-at="k"] gets is-on at step k and is-past before it; the
// stepper gets data-kit-step="k"; the readout copies item k, after the optional data-kit-count
// line ("Stop {k} of {n}."). Before the first press nothing is chosen and the picture is whole.
NKit.wire('stepper', el => {
  const q = s => el.querySelector(s);
  const items = [...q('[data-kit-steps]').children];
  const parts = [...el.querySelectorAll('[data-kit-at]')];
  const back = q('[data-kit-back]'), next = q('[data-kit-next]'), out = q('[data-kit-readout]');
  const count = el.dataset.kitCount || '';
  const n = items.length;
  let at = -1;

  const mark = (node, on) => {
    node.classList.toggle('is-on', on);
    if (on) node.setAttribute('aria-current', 'step');
    else node.removeAttribute('aria-current');
  };

  const show = i => {
    const had = document.activeElement;
    at = Math.max(0, Math.min(n - 1, i));
    el.dataset.kitStep = at;
    parts.forEach(p => {
      const k = Number(p.dataset.kitAt);
      p.classList.toggle('is-past', k < at);
      mark(p, k === at);
    });
    items.forEach((li, k) => mark(li, k === at));
    NKit.say(out, count.replace('{k}', at + 1).replace('{n}', n), items[at].textContent);
    back.disabled = at === 0;
    next.disabled = at === n - 1;
    // A button that just turned off would drop keyboard focus: hand it to the other one.
    if (had === back && back.disabled) next.focus();
    if (had === next && next.disabled) back.focus();
  };

  back.disabled = true;
  back.addEventListener('click', () => show(at - 1));
  next.addEventListener('click', () => show(at + 1));
  parts.forEach(p => p.addEventListener('click', () => show(Number(p.dataset.kitAt))));
  NKit.keys(el, d => show(d < -1 ? 0 : d > 1 ? n - 1 : at + d));
});
