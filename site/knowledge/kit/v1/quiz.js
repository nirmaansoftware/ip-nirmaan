// Knowledge kit v1 quiz. Contract: site/README.md, "Knowledge kit".
NKit.wire('quiz', el => el.querySelectorAll('fieldset').forEach(fs => {
const out = fs.querySelector('[data-kit-feedback]');
const why = v => [...fs.querySelectorAll('[data-kit-for]')].find(w => w.dataset.kitFor === v);
const clear = () => {
out.classList.remove('is-right', 'is-wrong');
NKit.say(out);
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
