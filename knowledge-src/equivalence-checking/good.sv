/* verilator lint_off DECLFILENAME */ module max3 (input logic [3:0] a, input logic [3:0] b, input logic [3:0] c,
             output logic [3:0] m);
  logic [3:0] bc;
  assign bc = (b > c) ? b : c;
  assign m  = (a > bc) ? a : bc;
endmodule
