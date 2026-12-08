// Self-checking testbench for /knowledge/latches/, "Try it".
// en is 1 from 0 to 10 ns and 0 from 10 to 20 ns. d pulses high from
// 5 to 6 ns, while the latch is open, and from 14 to 15 ns, while it is
// closed. The bench notes when q rises and falls and prints PASS only
// when q copies the first pulse (up at 5 ns, down at 6 ns) and ignores
// the second.
`timescale 1ns / 1ns
module d_latch_pulse_tb;
    logic en = 1'b1;
    logic d = 1'b0;
    logic q;
    time rise_at;
    time fall_at;
    logic moved_again;

    d_latch dut (.en(en), .d(d), .q(q));

    // Notes the first rise of q, the fall after it, and any later change.
    initial begin : watch
        @(posedge q) rise_at = $time;
        @(negedge q) fall_at = $time;
        @(q) moved_again = 1'b1;
    end

    initial begin
        $dumpfile("pulse.vcd");
        $dumpvars(0, d_latch_pulse_tb);
        #5 d = 1'b1;               // 5 ns: open, the pulse reaches q
        #1 d = 1'b0;               // 6 ns
        #4 en = 1'b0;              // 10 ns: closed
        #4 d = 1'b1;               // 14 ns: closed, q holds
        #1 d = 1'b0;               // 15 ns
        #5;                        // 20 ns
        if (rise_at == 5 && fall_at == 6 && moved_again !== 1'b1)
            $display("PASS: q rose at 5 ns, fell at 6 ns, and did not move after that");
        else
            $display("FAIL: q rose at %0t ns, fell at %0t ns, moved again: %b", rise_at, fall_at, moved_again);
        $finish;
    end
endmodule
