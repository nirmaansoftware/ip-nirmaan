// Glossary index: the glossary is one page per letter, and a link made before that, /knowledge/glossary/#<word>,
// moves to the word on its letter page. Each letter link carries its words (data-words, written by
// scripts/knowledge_nav.py). With scripts off the index lists every letter. Nothing is fetched or stored.
(() => {
  const word = location.hash.slice(1);
  if (!word) return;
  const page = [...document.querySelectorAll('a[data-words]')]
    .find(a => a.dataset.words.split(' ').includes(word));
  if (page) location.replace(`${page.getAttribute('href')}#${word}`);
})();
