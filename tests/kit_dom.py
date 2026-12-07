"""A tiny DOM stand-in that runs knowledge kit scripts under node, for tests (no browser, no npm).

It knows only what the kit scripts use: querySelectorAll with one compound selector (a tag, then
.class, then [attr], [attr="v"] or [attr~="v"]), id, children, dataset, classList, style,
attributes, textContent, click listeners, CSS.escape and setTimeout, whose callbacks run when the
stand-in settles after each step. ``run`` loads the page's markup and the scripts, then presses
buttons one by one and returns the whole tree after loading and after every press, as
``test_knowledge_kit.Node`` trees. Tests skip without node.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import test_knowledge_kit as kit

NODE = shutil.which("node")

HARNESS = r"""
const fs = require('fs'), vm = require('vm');
const input = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const timers = new Map();
let nextTimer = 1;
const dashed = k => 'data-' + k.replace(/[A-Z]/g, c => '-' + c.toLowerCase());
class El {
  constructor(n, parent) {
    this.tag = n.tag; this.tagName = n.tag.toUpperCase(); this.attrs = n.attrs; this.parentNode = parent;
    this.own = n.text; this.listeners = {}; this.style = {};
    this.kids = n.children.map(c => new El(c, this));
    const el = this;
    this.dataset = new Proxy({}, {
      get: (_, k) => typeof k === 'string' && dashed(k) in el.attrs ? (el.attrs[dashed(k)] ?? '') : undefined,
      set: (_, k, v) => { el.attrs[dashed(k)] = String(v); return true; },
    });
    const list = () => (el.attrs.class || '').split(/\s+/).filter(Boolean);
    this.classList = {
      contains: c => list().includes(c),
      add: (...cs) => { el.attrs.class = [...new Set([...list(), ...cs])].join(' '); },
      remove: (...cs) => { el.attrs.class = list().filter(c => !cs.includes(c)).join(' '); },
      toggle: (c, force) => {
        const on = force === undefined ? !list().includes(c) : !!force;
        if (on) el.classList.add(c); else el.classList.remove(c);
        return on;
      },
    };
  }
  get id() { return this.attrs.id || ''; }
  get children() { return this.kids; }
  getAttribute(k) { return k in this.attrs ? (this.attrs[k] ?? '') : null; }
  hasAttribute(k) { return k in this.attrs; }
  setAttribute(k, v) { this.attrs[k] = String(v); }
  removeAttribute(k) { delete this.attrs[k]; }
  get textContent() { return this.own + this.kids.map(k => k.textContent).join(''); }
  set textContent(v) { this.kids = []; this.own = String(v); }
  get disabled() { return 'disabled' in this.attrs; }
  set disabled(v) { if (v) this.attrs.disabled = ''; else delete this.attrs.disabled; }
  addEventListener(type, fn) { (this.listeners[type] ||= []).push(fn); }
  dispatch(type, extra) {
    const e = { type, target: this, preventDefault() {}, ...extra };
    for (let n = this; n; n = n.parentNode) (n.listeners[type] || []).forEach(f => f(e));
  }
  click() { if (!this.disabled) this.dispatch('click'); }
  focus() { document.activeElement = this; }
  descendants() { return this.kids.flatMap(k => [k, ...k.descendants()]); }
  querySelectorAll(sel) { return this.descendants().filter(e => matches(e, sel)); }
  querySelector(sel) { return this.querySelectorAll(sel)[0] || null; }
}
function matches(el, sel) {
  const m = /^([a-z0-9]*)((?:\.[\w-]+)*)((?:\[[^\]]+\])*)$/.exec(sel.trim());
  if (!m) throw new Error('the stand-in cannot read the selector ' + sel);
  if (m[1] && el.tag !== m[1]) return false;
  if (m[2].split('.').slice(1).some(c => !el.classList.contains(c))) return false;
  for (const [, name, op, val] of m[3].matchAll(/\[([\w-]+)(?:(~?=)"([^"]*)")?\]/g)) {
    const a = el.getAttribute(name);
    if (a === null) return false;
    if (op === '=' && a !== val) return false;
    if (op === '~=' && !a.split(/\s+/).includes(val)) return false;
  }
  return true;
}
const root = new El(input.tree, null);
const html = new El({ tag: 'html', attrs: { class: input.motion ? 'js motion' : 'js' }, text: '', children: [] }, null);
globalThis.window = globalThis;
globalThis.document = {
  readyState: 'complete', documentElement: html, activeElement: null,
  querySelectorAll: s => root.querySelectorAll(s), querySelector: s => root.querySelector(s),
  addEventListener() {},
};
globalThis.addEventListener = () => {};
globalThis.CSS = { escape: s => s };
globalThis.setTimeout = fn => { timers.set(nextTimer, fn); return nextTimer++; };
globalThis.clearTimeout = id => { timers.delete(id); };
const settle = () => { while (timers.size) { const [id, fn] = timers.entries().next().value; timers.delete(id); fn(); } };
const ser = e => ({ tag: e.tag, attrs: { ...e.attrs }, text: e.own, children: e.kids.map(ser) });
for (const path of input.scripts) vm.runInThisContext(fs.readFileSync(path, 'utf8'), { filename: path });
settle();
const snaps = [ser(root)];
for (const [sel, index] of input.presses) {
  const el = root.querySelectorAll(sel)[index];
  if (!el) throw new Error('nothing to press at ' + sel + ' ' + index);
  el.focus();
  el.click();
  settle();
  snaps.push(ser(root));
}
process.stdout.write(JSON.stringify(snaps));
"""


def _tree(node: kit.Node) -> dict:
    return {"tag": node.tag, "attrs": node.attrs, "text": node.text, "children": [_tree(c) for c in node.children]}


def _node(data: dict, parent: kit.Node | None = None) -> kit.Node:
    node = kit.Node(data["tag"], data["attrs"], parent)
    node.text = data["text"]
    node.children = [_node(c, node) for c in data["children"]]
    return node


def run(html: str, scripts: list[Path], presses: list[tuple[str, int]], tmp: Path,
        motion: bool = False) -> list[kit.Node]:
    """The page after loading, then after each press of the index-th match of a selector."""
    harness, data = tmp / "harness.js", tmp / "input.json"
    harness.write_text(HARNESS, encoding="utf-8")
    data.write_text(json.dumps({"tree": _tree(kit.parse(html)), "scripts": [str(p) for p in scripts],
                                "presses": presses, "motion": motion}), encoding="utf-8")
    done = subprocess.run([NODE, str(harness), str(data)], capture_output=True, text=True, timeout=60, check=False)
    assert done.returncode == 0, done.stderr
    return [_node(snap) for snap in json.loads(done.stdout)]
