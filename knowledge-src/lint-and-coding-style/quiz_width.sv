`timescale 1ns/1ns
module quiz_width (
  input  logic [7:0] a,
  input  logic [7:0] b,
  output logic [3:0] s
);
  assign s = a + b;
endmodule
