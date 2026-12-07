// Every picture and every state is drawn in the HTML; this only moves between them: it prints the
// wafer field by field, shows the chosen light, and slides the new layer. Runs at the end of the
// body, so every target element exists.
{
const $ = id => document.getElementById(id);
const moving = document.documentElement.classList.contains('motion');

// Print a whole wafer. The fields are drawn in print order, back and forth in rows.
{
  const fields = [...document.querySelectorAll('#wafer .f')], spot = $('spot'), print = $('print');
  let done = fields.filter(f => f.classList.contains('p')).length, timer = 0;
  const show = () => {
    $('done').textContent = done;
    print.disabled = done === fields.length || timer !== 0;
    const f = timer && fields[done];
    if (f) { spot.setAttribute('x', f.x.baseVal.value - 3); spot.setAttribute('y', f.y.baseVal.value - 3); }
    spot.setAttribute('visibility', f ? 'visible' : 'hidden');
  };
  const step = () => {
    if (done < fields.length) fields[done++].classList.add('p');
    timer = done < fields.length ? setTimeout(step, 110) : 0;
    show();
  };
  print.addEventListener('click', () => {
    if (moving) timer = setTimeout(step, 110);
    else while (done < fields.length) fields[done++].classList.add('p');
    show();
  });
  $('reset').addEventListener('click', () => {
    clearTimeout(timer); timer = 0; done = 0;
    fields.forEach(f => f.classList.remove('p'));
    show();
  });
}

// Thinner light draws thinner lines: one button, one drawing and one text per light.
{
  const buttons = document.querySelectorAll('#lights button');
  const parts = [document.querySelectorAll('#lsvg .lg'), document.querySelectorAll('#ltxt .lt')];
  buttons.forEach((b, i) => b.addEventListener('click', () => {
    parts.forEach(list => list.forEach((el, n) => el.classList.toggle('cur', n === i)));
    buttons.forEach((el, n) => el.setAttribute('aria-pressed', n === i));
  }));
}

// Line up every layer: the slider moves the new layer two units a step.
{
  const input = $('nudge'), svg = $('gsvg'), out = $('verdict');
  const render = () => {
    const v = Number(input.value), ok = Math.abs(v) <= 1;
    $('layer').setAttribute('transform', `translate(${v * 2} 0)`);
    svg.classList.toggle('ok', ok);
    out.textContent = out.dataset[ok ? 'ok' : Math.abs(v) <= 6 ? 'close' : 'miss'];
  };
  input.addEventListener('input', render);
  render();
}
}
