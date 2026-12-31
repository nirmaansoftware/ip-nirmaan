// The catalog is already in the HTML. Filter locally, without requests.
(() => {
  const box = document.querySelector('[data-route-filter]');
  const route = document.getElementById('lesson-route');
  if (!box || !route) return;
  const input = box.querySelector('input');
  const level = box.querySelector('select');
  const output = box.querySelector('output');
  const fold = text => text.normalize('NFKD').toLowerCase().replace(/\s+/g, ' ').trim();
  const groups = [...route.children].map(course => ({
    course,
    title: fold(course.querySelector('h3').textContent),
    lessons: [...course.querySelectorAll('[data-lesson-level]')]
  }));
  function filter() {
    const terms = fold(input.value).split(' ').filter(Boolean);
    let count = 0;
    for (const {course, title, lessons} of groups) {
      let shown = 0;
      for (const lesson of lessons) {
        const searchable = fold(title + ' ' + (lesson.querySelector('a')?.textContent || lesson.textContent));
        const match = terms.every(term => searchable.includes(term));
        lesson.hidden = !match || (level.value !== '' && lesson.dataset.lessonLevel !== level.value);
        if (!lesson.hidden) shown++;
      }
      course.hidden = shown === 0;
      count += shown;
    }
    output.textContent = count ? `${count} lesson${count === 1 ? '' : 's'} shown` : 'No matching lessons. Try another search or level.';
  }
  // Completion marks live only on this page.
  const progress = document.querySelector('[data-route-progress]');
  if (progress) {
    const toggle = progress.querySelector('input');
    const clear = progress.querySelector('button');
    const summary = progress.querySelector('output');
    const links = groups.flatMap(({lessons}) => lessons.map(li => [li, li.querySelector('a')]))
      .filter(([, link]) => link);
    const valid = new Set(links.map(([, link]) => link.getAttribute('href')));
    const done = new Set();
    const marks = [];
    const update = () => {
      summary.textContent = `${done.size} of ${valid.size} lessons marked complete`;
      clear.disabled = done.size === 0;
      for (const {id, mark, check} of marks) {
        check.checked = done.has(id);
        mark.hidden = !toggle.checked;
      }
    };
    for (const [li, link] of links) {
      const id = link.getAttribute('href');
      const mark = document.createElement('label');
      mark.className = 'route-mark';
      const check = document.createElement('input');
      check.type = 'checkbox';
      check.setAttribute('aria-label', `Mark ${link.textContent} complete`);
      mark.append(check, 'Complete');
      li.append(mark);
      marks.push({id, mark, check});
      check.addEventListener('change', () => {
        if (check.checked) done.add(id);
        else done.delete(id);
        update();
      });
    }
    toggle.checked = false;
    toggle.addEventListener('change', update);
    clear.addEventListener('click', () => { done.clear(); update(); });
    progress.hidden = false;
    update();
  }
  input.addEventListener('input', filter);
  level.addEventListener('change', filter);
  box.hidden = false;
  filter();
})();
