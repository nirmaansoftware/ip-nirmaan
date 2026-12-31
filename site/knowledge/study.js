// Keep the worked answers and lesson links usable without scripting.
for (const question of document.querySelectorAll('.study-question')) {
  const choices = question.querySelectorAll('button');
  const status = question.querySelector('[role="status"]');
  for (const choice of choices) {
    choice.setAttribute('aria-pressed', 'false');
    choice.addEventListener('click', () => {
      for (const other of choices) {
        other.setAttribute('aria-pressed', String(other === choice));
      }
      const result = choice.hasAttribute('data-correct') ? 'Correct. ' : 'Try again. ';
      status.textContent = result + choice.dataset.hint;
    });
    choice.removeAttribute('hidden');
  }
}
