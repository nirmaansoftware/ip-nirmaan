/* verilator lint_off DECLFILENAME */ module max3 (input logic [3:0] a, input logic [3:0] b, input logic [3:0] c,
             output logic [3:0] m);
  logic [3:0] partial;
  assign partial = (a > b) ? a : b;
  assign m  = (partial > c) ? partial : c;
endmodule
