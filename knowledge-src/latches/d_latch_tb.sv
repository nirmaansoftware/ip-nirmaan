// Self-checking testbench for /knowledge/latches/, the central picture.
// en is 1 from 0 to 10 ns, 0 from 10 to 20 ns and 1 from 20 to 30 ns;
// d rises at 3 ns, falls at 7 ns, rises at 12 ns, falls at 15 ns and
// rises at 24 ns. The bench checks q against the values worked out by
// hand at points between the changes and prints PASS only when all match.
`timescale 1ns / 1ns
module d_latch_tb;
    logic en = 1'b1;
    logic d = 1'b0;
    logic q;
    integer errors = 0;

    d_latch dut (.en(en), .d(d), .q(q));

    task automatic expect_q(input logic want);
        if (q !== want) begin
            $display("FAIL at %0t ns: en=%b d=%b q=%b, expected q=%b", $time, en, d, q, want);
            errors = errors + 1;
        end
    endtask

    initial begin
        $dumpfile("latch.vcd");
        $dumpvars(0, d_latch_tb);
        #1 expect_q(1'b0);
        #2 d = 1'b1;               // 3 ns: open, q follows
        #1 expect_q(1'b1);
        #3 d = 1'b0;               // 7 ns: open, q follows
        #1 expect_q(1'b0);
        #2 en = 1'b0;              // 10 ns: closed
        #2 d = 1'b1;               // 12 ns: closed, q holds
        #1 expect_q(1'b0);
        #2 d = 1'b0;               // 15 ns: closed, q holds
        #1 expect_q(1'b0);
        #4 en = 1'b1;              // 20 ns: open again, d is 0
        #1 expect_q(1'b0);
        #3 d = 1'b1;               // 24 ns: open, q follows
        #1 expect_q(1'b1);
        #5;                        // 30 ns
        if (errors == 0) $display("PASS: q matched at all 7 checks");
        $finish;
    end
endmodule
