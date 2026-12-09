`timescale 1ns/1ns
module sens_list (
  input  logic a,
  input  logic b,
  output logic y
);
  always @(a) y = a & b;
endmodule
