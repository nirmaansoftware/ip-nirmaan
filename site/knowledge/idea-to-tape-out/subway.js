// The chip-design subway: Back and Next move the ring from station to station,
// and the readout says what happens there and which tools are used. The map
// itself is drawn in the HTML; this file only moves the ring and the text.
{
const STOPS = [
  ['Spec', 'People write down what the chip must do: its jobs, how fast it must be, how much power it may use and what it connects to.',
    'Tools: none special yet. This stop is documents, sums and long talks.'],
  ['Architecture', 'The big blocks are chosen, like processor cores, memory and doors to the outside, and how data travels between them. Ideas are often tried first in quick models.',
    'Tools: ordinary programming languages and spreadsheets, not special chip tools.'],
  ['RTL', 'The design is written as code in a hardware description language such as Verilog, SystemVerilog or VHDL. A lint checker reads it for likely mistakes.',
    'Free and open: Verilator (lint), GHDL (VHDL).', 'Sold: the simulators at the next station read and check this code too.'],
  ['Verification', 'The code is tested with pretend inputs and every answer is compared with the spec. It runs alongside the code writing and is a large share of the work. Part 2 covers it.',
    'Free and open: Verilator (simulation), GHDL, Yosys (formal checks).', 'Sold: Siemens EDA (Questa One).'],
  ['Synthesis', 'A tool turns the code into a netlist: ready-made cells made for the factory’s process and the wires between them. Test doors (scan chains) are added so each finished chip can be tested.',
    'Free and open: Yosys.', 'Sold: Cadence, Synopsys (Fusion Compiler).'],
  ['Place and route', 'Floorplan the big blocks, place every cell, grow the clock tree that carries the beat to every corner, and draw the metal wires.',
    'Free and open: OpenROAD.', 'Sold: Cadence, Synopsys (Fusion Compiler).'],
  ['Signoff checks', 'Is every signal on time? Does the drawing obey the factory’s rules (DRC)? Does it match the circuit (LVS)? If timing fails, take the loop back to synthesis or place and route.',
    'Free and open: OpenROAD (timing), KLayout (DRC and LVS scripts), Magic (layout, DRC).', 'Sold: Cadence, Siemens EDA (Calibre).'],
  ['Tape-out', 'The checked drawing goes to the factory, which turns it into stencils and prints the chip. The first chips are tested, and fixes may need another trip, called a spin.',
    'Free and open: KLayout (to view the final layout file).', 'Sold: no new tool; the work moves to the factory.'],
];
const GAP = 66;
const $ = id => document.getElementById(id);
const dot = $('dot'), say = $('say'), back = $('back'), next = $('next');
const stations = document.querySelectorAll('.metro .st');
let at = 0;

function show(i) {
  at = i;
  dot.style.transform = `translateY(${i * GAP}px)`;
  stations.forEach((g, k) => g.classList.toggle('on', k === i));
  const [name, what, ...tools] = STOPS[i];
  say.textContent = '';
  const b = document.createElement('b');
  b.textContent = `Station ${i + 1} of ${STOPS.length}: ${name}.`;
  say.append(b, ` ${what}`);
  tools.forEach(t => {
    const s = document.createElement('span');
    s.textContent = t;
    say.append(s);
  });
  back.disabled = i === 0;
  next.disabled = i === STOPS.length - 1;
  // A button that just became disabled drops keyboard focus: hand it to the other one.
  if (back.disabled && document.activeElement === back) next.focus();
  if (next.disabled && document.activeElement === next) back.focus();
}

if (dot && say && back && next) {
  back.addEventListener('click', () => { if (at > 0) show(at - 1); });
  next.addEventListener('click', () => { if (at < STOPS.length - 1) show(at + 1); });
}
}
