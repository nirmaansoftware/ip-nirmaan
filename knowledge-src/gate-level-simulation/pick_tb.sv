`timescale 1ns/1ns
module pick_tb;
  reg sel, a, b;
  wire y;
  pick dut (.sel(sel), .a(a), .b(b), .y(y));
  initial begin
    sel = 1'bx; a = 0; b = 1;
    #1 $display("sel=%b a=%b b=%b y=%b", sel, a, b, y);
  end
endmodule
