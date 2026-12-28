module reach (input logic clk, input logic en); /* verilator lint_off PROCASSINIT */
  logic [3:0] count = 0;

  always_ff @(posedge clk)
    if (en) count <= (count == 4'd9) ? 4'd0 : count + 4'd1;

`ifdef FORMAL
  always_comb assert (count <= 4'd9);   // never above 9, for any inputs
  always_comb cover (count == 4'd9);    // show one way to get to 9
`endif
endmodule
