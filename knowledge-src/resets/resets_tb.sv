// Self-checking testbench for /knowledge/resets/: three 4-bit counters on one
// clock and one active-low reset. clk is 0 at 0 ns and rises at 5, 15, 25 ns
// and every 10 ns after. rst_n is 1 at 0 ns, low from 2 to 12 ns and again
// from 48 to 62 ns. The run ends at 68 ns.
//   qs: count_sync, a synchronous reset
//   qa: count_async, an asynchronous reset
//   qn: count_none, no reset
// The bench checks all three at fixed times and prints PASS only when every
// value is the one worked out by hand.
`timescale 1ns/1ns
module resets_tb;
    logic clk;
    // One net drives both kinds of reset only so the counters can be compared
    // in one run. A design picks one kind; Verilator's -Wall reports a net used
    // both ways as SYNCASYNCNET.
    /* verilator lint_off SYNCASYNCNET */
    logic rst_n;
    /* verilator lint_on SYNCASYNCNET */
    logic [3:0] qs, qa, qn;
    integer errors = 0;

    count_sync  u_sync  (.clk(clk), .rst_n(rst_n), .q(qs));
    count_async u_async (.clk(clk), .rst_n(rst_n), .q(qa));
    count_none  u_none  (.clk(clk), .q(qn));

    initial clk = 1'b0;
    always #5 clk = ~clk;

    initial begin
        rst_n = 1'b1;
        #2  rst_n = 1'b0;   //  2 ns
        #10 rst_n = 1'b1;   // 12 ns
        #36 rst_n = 1'b0;   // 48 ns
        #14 rst_n = 1'b1;   // 62 ns
    end

    task automatic expect_q(input logic [3:0] want_s, input logic [3:0] want_a);
        $display("%0t ns: rst_n %b, sync %b, async %b, none %b", $time, rst_n, qs, qa, qn);
        if (qs !== want_s || qa !== want_a || qn !== 4'bxxxx) begin
            $display("FAIL at %0t ns: expected sync %b, async %b, none xxxx", $time, want_s, want_a);
            errors = errors + 1;
        end
    endtask

    initial begin
        $dumpfile("resets.vcd");
        $dumpvars(0, resets_tb);
        #1  expect_q(4'bxxxx, 4'bxxxx);  //  1 ns: nothing has set any counter
        #2  expect_q(4'bxxxx, 4'd0);     //  3 ns: async cleared when rst_n fell at 2 ns
        #3  expect_q(4'd0,    4'd0);     //  6 ns: sync cleared at the edge at 5 ns
        #7  expect_q(4'd0,    4'd0);     // 13 ns: rst_n is 1 again; no edge yet
        #3  expect_q(4'd1,    4'd1);     // 16 ns: both count at 15 ns
        #10 expect_q(4'd2,    4'd2);     // 26 ns
        #10 expect_q(4'd3,    4'd3);     // 36 ns
        #10 expect_q(4'd4,    4'd4);     // 46 ns
        #3  expect_q(4'd4,    4'd0);     // 49 ns: async cleared at 48 ns; sync waits
        #7  expect_q(4'd0,    4'd0);     // 56 ns: sync cleared at the edge at 55 ns
        #7  expect_q(4'd0,    4'd0);     // 63 ns: rst_n is 1 again; no edge yet
        #3  expect_q(4'd1,    4'd1);     // 66 ns: both count at 65 ns
        #2;                              // 68 ns: the run ends
        if (errors == 0)
            $display("PASS: async 0 from 2 ns and 48 ns; sync 0 at the edges at 5 ns and 55 ns; both 1 to 4, then 1 at 65 ns; no-reset counter x throughout");
        $finish;
    end
endmodule
