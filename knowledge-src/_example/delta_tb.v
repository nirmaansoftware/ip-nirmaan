// Resets q at 5 ns, then drives one rising edge of clk at 10 ns with d = 1, and prints each
// change of q and y.
`timescale 1ns/1ns
module delta_tb;
    reg  clk = 1'b0;
    reg  rst = 1'b1;
    reg  d = 1'b1;
    wire q, y;
    delta_ff dut (.clk(clk), .rst(rst), .d(d), .q(q), .y(y));
    // These two print each change of q and y, so they wait on q and y while the flip-flop's clocked
    // block also reads them: Verilator 5.020 calls that SYNCASYNCNET. It is a bench, not hardware.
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
