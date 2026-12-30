module bug (input logic clk, input logic push, input logic pop); /* verilator lint_off PROCASSINIT */
  logic [2:0] used = 0;   // entries in a FIFO with room for 4

  always_ff @(posedge clk) begin
    if (push && !pop && used != 3'd4)      used <= used + 3'd1;
    else if (pop && !push && used != 3'd0)  used <= used - 3'd1;
    if (push && pop && used == 3'd4) used <= used + 3'd1;   // the bug
  end

`ifdef FORMAL
  always_comb assert (used <= 3'd4);
`endif
endmodule
