`timescale 1ns/1ns
module sign_fix (
  input  logic        [7:0]  n,
  input  logic signed [7:0]  d,
  output logic        [15:0] total
);
  assign total = 16'(n) + 16'(d);  // each one widened by its own kind
endmodule
