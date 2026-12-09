// Self-checking testbench for /knowledge/blocking-and-nonblocking/. clk starts
// at 0 and rises at 5, 15, 25 and 35 ns. d is 1 from 12 to 22 ns. Two
// two-stage shift registers take d: q1, q2 written with <= and q1b, q2b
// written with =. Two swaps load a = 3, b = 5 at the edge at 5 ns (load is 1
// until 10 ns), then swap at every later edge: a, b with <= and ab, bb with =.
// The bench prints every value just before and just after each edge, checks
// them against the values worked out by hand, and prints PASS only when all
// of them hold. The run ends at 40 ns.
`timescale 1ns/1ns
module blocking_tb;
    logic clk;
    logic d = 1'b0;
    logic load = 1'b1;
    logic q1, q2, q1b, q2b;
    logic [3:0] a, b, ab, bb;
    integer errors = 0;

    shift_nonblocking sn (.clk(clk), .d(d), .q1(q1), .q2(q2));
    shift_blocking    sb (.clk(clk), .d(d), .q1(q1b), .q2(q2b));
    swap_nonblocking  wn (.clk(clk), .load(load), .a(a), .b(b));
    swap_blocking     wb (.clk(clk), .load(load), .a(ab), .b(bb));

    initial clk = 1'b0;
    always #5 clk = ~clk;

    initial begin
        #10 load = 1'b0;
        #2  d = 1'b1;
        #10 d = 1'b0;
    end

    task automatic show(input string when);
        $display("%0t ns, %s: d %b, q1 %b, q2 %b, q1b %b, q2b %b; a %0d, b %0d, ab %0d, bb %0d",
                 $time, when, d, q1, q2, q1b, q2b, a, b, ab, bb);
    endtask

    task automatic expect_shift(input logic [3:0] want);
        if ({q1, q2, q1b, q2b} !== want) begin
            $display("FAIL at %0t ns: q1 q2 q1b q2b %b, expected %b", $time, {q1, q2, q1b, q2b}, want);
            errors = errors + 1;
        end
    endtask

    task automatic expect_swap(input logic [3:0] want_a, want_b, want_ab, want_bb);
        if (a !== want_a || b !== want_b || ab !== want_ab || bb !== want_bb) begin
            $display("FAIL at %0t ns: a %0d, b %0d, ab %0d, bb %0d", $time, a, b, ab, bb);
            errors = errors + 1;
        end
    endtask

    initial begin
        $dumpfile("blocking.vcd");
        $dumpvars(0, blocking_tb);
        #4  show("before the edge");
            expect_shift(4'bxxxx);
        #2  show("after the edge");
            expect_shift(4'b0x00);
            expect_swap(3, 5, 3, 5);
        #8  show("before the edge");
            expect_shift(4'b0x00);
        #2  show("after the edge");
            expect_shift(4'b1011);
            expect_swap(5, 3, 5, 5);
        #8  show("before the edge");
            expect_shift(4'b1011);
        #2  show("after the edge");
            expect_shift(4'b0100);
            expect_swap(3, 5, 5, 5);
        #8  show("before the edge");
        #2  show("after the edge");
            expect_shift(4'b0000);
            expect_swap(5, 3, 5, 5);
        #4;
        if (errors == 0)
            $display("PASS: <= gives q2 0 then 1 and swaps 3, 5 to 5, 3; = gives q2b the new q1b and 5, 5");
        $finish;
    end
endmodule
