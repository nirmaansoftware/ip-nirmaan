// Self-checking testbench for /knowledge/flip-flops/, "Try it".
// The same latch and flip-flop on one clock input: clk is 1 from 0 to 5 ns
// and rises again at 10 and 20 ns, high for 5 ns each time. d pulses high
// from 12 to 14 ns, while clk is 1, and from 16 to 18 ns, while clk is 0;
// d is 0 at every rising edge. The bench prints PASS only when the latch's
// Q copies the first pulse and ignores the second, and the flip-flop's Q
// never changes.
`timescale 1ns / 1ns
module pulse_tb;
    logic clk;
    logic d = 1'b0;
    logic q_latch;
    logic q_ff;
    time latch_rise, latch_fall;
    logic latch_more, ff_moved;

    d_latch     latch (.en(clk), .d(d), .q(q_latch));
    d_flip_flop ff    (.clk(clk), .d(d), .q(q_ff));

    // clk is 1 from 0 to 5 ns, then changes every 5 ns.
    initial begin : clock
        clk = 1'b1;
        forever #5 clk = ~clk;
    end

    // Note when the latch's Q rises, when it falls after that, and any later
    // change; and any change of the flip-flop's Q after it starts at 0.
    initial begin : watch_latch
        @(posedge q_latch) latch_rise = $time;
        @(negedge q_latch) latch_fall = $time;
        @(q_latch) latch_more = 1'b1;
    end
    initial begin : watch_ff
        #1 @(q_ff) ff_moved = 1'b1;
    end

    initial begin
        $dumpfile("pulse.vcd");
        $dumpvars(0, pulse_tb);
        #12 d = 1'b1;              // 12 ns: clk is 1, the latch is open
        #2  d = 1'b0;              // 14 ns
        #2  d = 1'b1;              // 16 ns: clk is 0, the latch is closed
        #2  d = 1'b0;              // 18 ns
        #6;                        // 24 ns: the run ends
        if (latch_rise === 12 && latch_fall === 14 && latch_more !== 1'b1 && ff_moved !== 1'b1 && q_ff === 1'b0)
            $display("PASS: the latch's Q was 1 from 12 to 14 ns only; the flip-flop's Q stayed 0");
        else
            $display("FAIL: latch Q rose at %0t ns, fell at %0t ns, moved again: %b; flip-flop Q moved: %b",
                     latch_rise, latch_fall, latch_more, ff_moved);
        $finish;
    end
endmodule
