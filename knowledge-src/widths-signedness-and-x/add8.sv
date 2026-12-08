`timescale 1ns/1ns
module add8 (
  input  logic [7:0] a,
  input  logic [7:0] b,
  output logic [7:0] sum8,
  output logic [8:0] sum9
);
  assign sum8 = a + b;                  // 8 bits: a carry out of bit 7 is lost
  assign sum9 = {1'b0, a} + {1'b0, b};  // 9 bits: room for the carry
endmodule
