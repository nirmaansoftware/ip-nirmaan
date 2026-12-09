`default_nettype none
`timescale 1ns/1ns
module count_none (
  input  logic       clk,
  input  logic       rst_n,
  input  logic       en,
  output logic [3:0] count,
  output logic       last
);
  logic [3:0] next;

  assign lsat = (count == 4'd9);

  always_comb begin
    next = count;
    if (en) next = (count == 4'd10) ? 4'd0 : count + 4'd1;
  end

  always_ff @(posedge clk or negedge rst_n)
    if (!rst_n) count <= 4'd0;
    else        count <= next;
endmodule
