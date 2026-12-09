`timescale 1ns/1ns
module extend (
  input  logic signed [3:0] s4,
  input  logic        [3:0] u4,
  output logic        [7:0] s8,
  output logic        [7:0] u8
);
  assign s8 = 8'(s4);  // signed: copies of bit 3 in front
  assign u8 = 8'(u4);  // unsigned: zeros in front
endmodule
