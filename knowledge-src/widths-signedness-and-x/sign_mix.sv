`timescale 1ns/1ns
module sign_mix (
  input  logic        [7:0]  n,
  input  logic signed [7:0]  d,
  output logic        [15:0] total
);
  assign total = n + d;  // n is unsigned, so d is read as unsigned
endmodule
