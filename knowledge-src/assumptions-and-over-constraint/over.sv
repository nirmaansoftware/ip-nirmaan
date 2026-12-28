/* verilator lint_off UNUSEDSIGNAL */ module over (input logic clk, input logic req, input logic full); /* verilator lint_off PROCASSINIT */
  /* verilator lint_off UNUSEDSIGNAL */ logic sent = 0;

  always_ff @(posedge clk)
    sent <= req;                     // bug: ignores full

`ifdef FORMAL
  logic was_full = 0;
  always_ff @(posedge clk) was_full <= full;
  always_comb assert (!(sent && was_full));  // never send when full
`ifdef TOO_STRONG
  always_comb assume (!full);        // full never happens: nothing left to check
`endif
  always_comb cover (was_full);      // can the full case happen at all?
`endif
endmodule
