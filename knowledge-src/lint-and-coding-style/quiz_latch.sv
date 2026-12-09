`timescale 1ns/1ns
module quiz_latch (
  input  logic       load,
  input  logic [7:0] d,
  output logic [7:0] r
);
  always_comb if (load) r = d;
endmodule
