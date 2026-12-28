// Edge at 5 ns: reset, q becomes 0. Edge at 10 ns: the flip-flop takes d.
// Two watchers print every change of q and y.
`timescale 1ns/1ns
module delta_tb #(parameter [0:0] D = 1'b1);
    reg  clk = 1'b0;
    reg  rst = 1'b1;
    reg  d = D;
    wire q, y;
    delta_ff dut (.clk(clk), .rst(rst), .d(d), .q(q), .y(y));
    /* verilator lint_off SYNCASYNCNET */
    always @(q) $display("%0t ns q changed: q=%b", $time, q);
    always @(y) $display("%0t ns y changed: y=%b", $time, y);
    /* verilator lint_on SYNCASYNCNET */
    initial begin
        #5 clk = 1'b1;
        #2 clk = 1'b0;
        rst = 1'b0;
        #3 clk = 1'b1;
        #1 $finish;
    end
endmodule
