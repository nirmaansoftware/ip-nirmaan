// A to Z: hide the entries that do not contain the typed text. The list is whole in the HTML; with
// scripts off the filter stays hidden and the page is a plain list. Nothing is fetched or stored.
(() => {
  const box = document.querySelector('[data-az]');
  const list = document.getElementById('az-list');
  if (!box || !list) return;
  const input = box.querySelector('input');
  const out = box.querySelector('output');
  const fold = s => s.toLowerCase().normalize('NFKD').replace(/[̀-ͯ]/g, '').replace(/\s+/g, ' ');
  const items = [...list.children].map(li => [li, fold(li.textContent)]);
  const show = () => {
    const q = fold(input.value).trim();
    let n = 0;
    items.forEach(([li, text]) => {
      li.hidden = !text.includes(q);
      n += !li.hidden;
    });
    out.textContent = q ? `${n} of ${items.length} shown` : '';
  };
  input.addEventListener('input', show);
  box.hidden = false;
  show();
})();
