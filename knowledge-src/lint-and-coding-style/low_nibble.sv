`timescale 1ns/1ns
module low_nibble (
  // Waiver: the display shows one digit, so data[7:4] is not needed.
  /* verilator lint_off UNUSEDSIGNAL */
  input  logic [7:0] data,
  /* verilator lint_on UNUSEDSIGNAL */
  output logic [3:0] digit
);
  assign digit = data[3:0];
endmodule
