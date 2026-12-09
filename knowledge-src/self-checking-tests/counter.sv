`timescale 1ns/1ns
// Counts 0 to 9, then back to 0. Planted bug: it wraps at 10, not 9.
module counter (
  input  logic       clk,
  input  logic       rst,
  input  logic       en,
  output logic [3:0] count
);
  always_ff @(posedge clk) begin
    if (rst)
      count <= 4'd0;
    else if (en)
      count <= (count == 4'd10) ? 4'd0 : count + 4'd1;
  end
endmodule
