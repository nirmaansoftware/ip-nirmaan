// Self-checking testbench for /knowledge/rtl-is-hardware/. Three modules hold
// the same three lines in three orders: rtl_parts (XOR, multiplexer,
// flip-flop), rtl_parts_swapped (the first two lines swapped) and
// rtl_parts_reversed (all three reversed). All three get the same inputs. clk
// starts at 0 and rises at 10 and 30 ns. a = 1, b = 1, c = 0, sel = 1
// from 0 ns; a falls to 0 at 22 ns. At 15, 25 and 35 ns the bench prints the
// inputs, the inner wire s and the outputs y and q of each order, checks them
// against the values worked out by hand, and prints PASS only when all of
// them hold.
`timescale 1ns/1ns
module rtl_parts_tb;
    logic clk;
    logic a = 1'b1;
    logic b = 1'b1;
    logic c = 1'b0;
    logic sel = 1'b1;
    logic y1, q1, y2, q2, y3, q3;
    integer errors = 0;

    rtl_parts          o1 (.clk(clk), .a(a), .b(b), .c(c), .sel(sel), .y(y1), .q(q1));
    rtl_parts_swapped  o2 (.clk(clk), .a(a), .b(b), .c(c), .sel(sel), .y(y2), .q(q2));
    rtl_parts_reversed o3 (.clk(clk), .a(a), .b(b), .c(c), .sel(sel), .y(y3), .q(q3));

    initial clk = 1'b0;
    always #10 clk = ~clk;

    initial #22 a = 1'b0;

    task automatic check(input logic want_s, input logic want_y, input logic want_q);
        $display("%0t ns: clk %b, a %b, b %b, c %b, sel %b; order 1: s %b, y %b, q %b; order 2: s %b, y %b, q %b; order 3: s %b, y %b, q %b",
                 $time, clk, a, b, c, sel, o1.s, y1, q1, o2.s, y2, q2, o3.s, y3, q3);
        if ({o1.s, o2.s, o3.s} !== {3{want_s}} || {y1, y2, y3} !== {3{want_y}} || {q1, q2, q3} !== {3{want_q}}) begin
            $display("FAIL at %0t ns: expected s %b, y %b, q %b in every order", $time, want_s, want_y, want_q);
            errors = errors + 1;
        end
    endtask

    initial begin
        #15 check(1'b0, 1'b0, 1'b0);
        #10 check(1'b1, 1'b1, 1'b0);
        #10 check(1'b1, 1'b1, 1'b1);
        if (errors == 0)
            $display("PASS: all three orders give s 0, 1, 1, y 0, 1, 1 and q 0, 0, 1 at 15, 25 and 35 ns");
        $finish;
    end
endmodule
