`timescale 1ns/1ns
module nibble_bare (
  input  logic [7:0] data,
  output logic [3:0] digit
);
  assign digit = data[3:0];
endmodule
