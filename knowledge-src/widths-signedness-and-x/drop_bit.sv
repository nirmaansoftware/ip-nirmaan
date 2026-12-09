`timescale 1ns/1ns
module drop_bit (
  input  logic [8:0] s9,
  output logic [7:0] keep8
);
  assign keep8 = s9;  // 9 bits into 8: bit 8 is dropped
endmodule
