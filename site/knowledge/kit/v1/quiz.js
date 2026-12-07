// Knowledge kit v1, Check yourself. Needs core.js first. Each fieldset inside data-kit="quiz"
// is one question: the learner picks a radio (predict), then presses Check. The feedback copies
// the explanation the page wrote for that option ([data-kit-for="<value>"] inside the question's
// details.kit-reveal, the scripts-off fallback, which kit.css hides once this file has wired it).
// Retries are unlimited; nothing is counted or kept.
NKit.wire('quiz', el => el.querySelectorAll('fieldset').forEach(fs => {
  const out = fs.querySelector('[data-kit-feedback]');
  const why = v => [...fs.querySelectorAll('[data-kit-for]')].find(w => w.dataset.kitFor === v);

  const clear = () => {
    out.classList.remove('is-right', 'is-wrong');
    out.textContent = '';
  };

  fs.querySelector('[data-kit-check]').addEventListener('click', () => {
    const pick = fs.querySelector('input[type=radio]:checked');
    const said = pick && why(pick.value);
    clear();
    if (!said) {
      NKit.say(out, out.dataset.kitEmpty || '');
      return;
    }
    const right = said.hasAttribute('data-kit-right');
    out.classList.add(right ? 'is-right' : 'is-wrong');
    NKit.say(out, said.textContent);
  });
  fs.addEventListener('change', clear);
}));
