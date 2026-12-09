`timescale 1ns/1ns
module partial_tb;
  logic [3:0] v;
  logic       p;

  initial begin
    $dumpfile("partial.vcd");
    $dumpvars(0, partial_tb);
    v = 4'b0100; p = 1'b0;
    #10 v[1] = 1'bx;           // one bit unknown: 01x0
    #10 p = 1'b1; p = 1'b0;    // p is 1 for no time at all
    #10 v = 4'b0110;
    #10 if (v === 4'b0110 && p === 1'b0) $display("PASS: v=%b p=%b", v, p);
        else                             $display("FAIL: v=%b p=%b", v, p);
    $finish;
  end
endmodule
