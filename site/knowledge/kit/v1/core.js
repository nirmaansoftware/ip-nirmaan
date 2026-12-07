// Knowledge kit v1, core (site/README.md, "Knowledge kit"). A page opts in with data-kit="<name>";
// components register with NKit.wire. All words come from the page; nothing animates without
// html.motion, which the shared bootstrap sets only with scripts on and no reduced-motion wish.
(() => {
  const root = document.documentElement;
  const motion = () => root.classList.contains('motion');

  // Write into an aria-live readout; emptied first so repeated words are announced again.
  // A newer call, or an empty one, cancels a write still waiting.
  const timers = new WeakMap();
  const say = (el, ...parts) => {
    const text = parts.join(' ').replace(/\s+/g, ' ').trim();
    clearTimeout(timers.get(el));
    el.textContent = '';
    if (text) timers.set(el, setTimeout(() => { el.textContent = text; }, 40));
  };

  // Arrow keys, Home and End inside el call step(-1), step(1) or a jump to either end.
  const KEYS = { ArrowLeft: -1, ArrowRight: 1, Home: -1e9, End: 1e9 };
  const keys = (el, step) => el.addEventListener('keydown', e => {
    const d = KEYS[e.key];
    if (d === undefined || e.altKey || e.ctrlKey || e.metaKey || /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName)) return;
    e.preventDefault();
    step(d);
  });

  // Run fn once, when el first comes into view, and only with motion on.
  const once = (el, fn) => {
    if (!motion()) return;
    const io = new IntersectionObserver(es => {
      if (es.some(e => e.isIntersecting)) { io.disconnect(); fn(); }
    }, { threshold: 0.4 });
    io.observe(el);
  };

  // Restart the page's animation on el (rules under .motion ... .is-playing).
  const play = el => {
    el.classList.remove('is-playing');
    void el.offsetWidth;
    el.classList.add('is-playing');
  };

  // Call fn once on each element naming this component, after the page has parsed.
  const wire = (name, fn) => {
    const go = () => document.querySelectorAll(`[data-kit~="${name}"]`).forEach(el => {
      const done = (el.dataset.kitReady || '').split(' ').filter(Boolean);
      if (done.includes(name)) return;
      fn(el);
      el.dataset.kitReady = done.concat(name).join(' ');
    });
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go);
    else go();
  };

  window.NKit = Object.freeze({ motion, say, keys, once, play, wire });

  // data-kit="play": plays once in view; a [data-kit-replay] button inside plays it again.
  wire('play', el => {
    once(el, () => play(el));
    el.querySelectorAll('[data-kit-replay]').forEach(b => b.addEventListener('click', () => play(el)));
  });

  // Print with every Go deeper open, then put them back.
  const opened = [];
  addEventListener('beforeprint', () => document.querySelectorAll('details.deeper:not([open])').forEach(d => {
    d.open = true;
    opened.push(d);
  }));
  addEventListener('afterprint', () => { opened.splice(0).forEach(d => { d.open = false; }); });
})();
