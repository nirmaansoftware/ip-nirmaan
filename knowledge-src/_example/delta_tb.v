// Drives one rising edge of clk at 10 ns with d = 1, and prints each change of q and y.
`timescale 1ns/1ns
module delta_tb;
    reg  clk = 1'b0;
    reg  d = 1'b1;
    wire q, y;
    delta_ff dut (.clk(clk), .d(d), .q(q), .y(y));
    always @(q) $display("%0t ns q changed: q=%b", $time, q);
    always @(y) $display("%0t ns y changed: y=%b", $time, y);
    initial begin
        #10 clk = 1'b1;
        #1 $finish;
    end
endmodule
