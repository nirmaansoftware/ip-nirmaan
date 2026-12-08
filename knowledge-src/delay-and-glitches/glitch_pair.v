// Two circuits that share their first gates, as drawn from circuit.toml:
//   F = AB + A'C        (an inverter, two AND gates, a two-input OR gate)
//   G = AB + A'C + BC   (the same, plus the consensus term BC and a three-input OR gate)
// Every gate takes 1 ns, a teaching model, not a real process.
`timescale 1ns / 1ns
module glitch_pair (
    input  wire a,
    input  wire b,
    input  wire c,
    output wire an,  // A', the inverter's output (NA in the drawing)
    output wire p,   // AB
    output wire q,   // A'C (NAC in the drawing)
    output wire r,   // BC, the consensus term
    output wire f,   // F = AB + A'C
    output wire g    // G = AB + A'C + BC
);
    not #1 g_na  (an, a);
    and #1 g_ab  (p, a, b);
    and #1 g_nac (q, an, c);
    and #1 g_bc  (r, b, c);
    or  #1 g_f   (f, p, q);
    or  #1 g_g   (g, p, q, r);
endmodule
