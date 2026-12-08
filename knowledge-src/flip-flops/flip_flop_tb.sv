// Self-checking testbench for /knowledge/flip-flops/, the central picture.
// One clock input and one D drive three circuits: a D latch enabled by clk,
// a rising-edge D flip-flop with a 1 ns clock-to-q delay, and a flip-flop
// built from two latches (master and slave). clk is 1 from 0 to 5 ns and
// rises again at 10, 20 and 30 ns, high for 5 ns each time; d rises at 13 ns
// and falls at 24 ns. The bench prints every change, checks the times and
// values worked out by hand, and prints PASS only when all of them hold.
`timescale 1ns / 1ns
module flip_flop_tb;
    logic clk;
    logic d = 1'b0;
    logic q_latch;
    logic q_ff;
    logic m;
    logic q_ms;
    integer errors = 0;
    time latch_rise, latch_fall, ff_rise, ff_fall;
    logic latch_more, ff_more;

    d_latch      latch (.en(clk), .d(d), .q(q_latch));
    d_flip_flop  ff    (.clk(clk), .d(d), .q(q_ff));
    master_slave ms    (.clk(clk), .d(d), .m(m), .q(q_ms));

    // clk is 1 from 0 to 5 ns, then changes every 5 ns.
    initial begin : clock
        clk = 1'b1;
        forever #5 clk = ~clk;
    end

    // Note when each Q rises, when it falls after that, and any later change.
    initial begin : watch_latch
        @(posedge q_latch) latch_rise = $time;
        @(negedge q_latch) latch_fall = $time;
        @(q_latch) latch_more = 1'b1;
    end
    initial begin : watch_ff
        @(posedge q_ff) ff_rise = $time;
        @(negedge q_ff) ff_fall = $time;
        @(q_ff) ff_more = 1'b1;
    end

    always @(d) $display("%0t ns: D changes to %b", $time, d);
    always @(q_latch) $display("%0t ns: the latch's Q changes to %b", $time, q_latch);
    always @(q_ff) $display("%0t ns: the flip-flop's Q changes to %b", $time, q_ff);
    always @(m) $display("%0t ns: the master's output M changes to %b", $time, m);
    always @(q_ms) $display("%0t ns: the two-latch flip-flop's Q changes to %b", $time, q_ms);

    // Values at one time: latch Q, flip-flop Q, master M, two-latch Q.
    task automatic expect_all(input logic want_latch, input logic want_ff,
                              input logic want_m, input logic want_ms);
        if (q_latch !== want_latch || q_ff !== want_ff || m !== want_m || q_ms !== want_ms) begin
            $display("FAIL at %0t ns: latch Q=%b ff Q=%b M=%b ms Q=%b, expected %b %b %b %b",
                     $time, q_latch, q_ff, m, q_ms, want_latch, want_ff, want_m, want_ms);
            errors = errors + 1;
        end
    endtask

    initial begin
        $dumpfile("flip_flop.vcd");
        $dumpvars(0, flip_flop_tb);
        #12 expect_all(1'b0, 1'b0, 1'b0, 1'b0);  // 12 ns: clk 1 since 10, d still 0
        #1  d = 1'b1;                             // 13 ns: d rises while clk is 1
        #1  expect_all(1'b1, 1'b0, 1'b0, 1'b0);  // 14 ns: the open latch followed; the master is closed
        #2  expect_all(1'b1, 1'b0, 1'b1, 1'b0);  // 16 ns: clk 0, the master is open, the slave holds
        #6  expect_all(1'b1, 1'b1, 1'b1, 1'b1);  // 22 ns: after the edge at 20 ns both flip-flops show 1
        #2  d = 1'b0;                             // 24 ns: d falls while clk is 1
        #1  expect_all(1'b0, 1'b1, 1'b1, 1'b1);  // 25 ns: the latch followed; the flip-flops hold 1
        #2  expect_all(1'b0, 1'b1, 1'b0, 1'b1);  // 27 ns: clk 0, the master follows d to 0, the slave holds
        #5  expect_all(1'b0, 1'b0, 1'b0, 1'b0);  // 32 ns: after the edge at 30 ns both flip-flops show 0
        #6;                                       // 38 ns: the run ends
        if (latch_rise !== 13 || latch_fall !== 24 || latch_more === 1'b1) begin
            $display("FAIL: the latch's Q rose at %0t ns, fell at %0t ns, moved again: %b",
                     latch_rise, latch_fall, latch_more);
            errors = errors + 1;
        end
        if (ff_rise !== 21 || ff_fall !== 31 || ff_more === 1'b1) begin
            $display("FAIL: the flip-flop's Q rose at %0t ns, fell at %0t ns, moved again: %b",
                     ff_rise, ff_fall, ff_more);
            errors = errors + 1;
        end
        if (errors == 0)
            $display("PASS: latch Q 13 to 24 ns, flip-flop Q 21 to 31 ns, all 7 value checks");
        $finish;
    end
endmodule
