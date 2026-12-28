module ind (input logic clk); /* verilator lint_off PROCASSINIT */
  logic [3:0] a = 0;
  /* verilator lint_off UNUSEDSIGNAL */ logic [3:0] b = 0;

  // a counts 0 to 9; b is a copy one step behind
  always_ff @(posedge clk) begin
    a <= (a == 4'd9) ? 4'd0 : a + 4'd1;
    b <= a;
  end

`ifdef FORMAL
  always_comb assert (b != 4'd12);
`ifdef HELPER
  always_comb assert (a <= 4'd9);    // the helper invariant
`endif
`endif
endmodule
