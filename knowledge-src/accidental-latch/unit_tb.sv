// Self-checking bench for /knowledge/accidental-latch/. Every input changes
// every 10 ns and the outputs are checked 5 ns later, so every check sees
// settled values (the units have no delays).
//   op, a, b drive unit_latch (y_latch), unit_fixed (y_fixed), unit_first
//   (y_first) and unit_empty (y_empty): the central picture and the worked
//   example, 0 to 60 ns.
//   Try it, runs A and B: op_a, a_a, b_a and op_b, a_b, b_b drive their own
//   unit_latch and unit_fixed; op becomes 11 at 10 ns and b rises at 20 ns.
//   en, d drive en_latch (q): q follows d while en is 1 and holds while en
//   is 0.
// The bench prints every check and PASS only when all of them hold.
`timescale 1ns/1ns
module unit_tb;
    logic [1:0] op, op_a, op_b;
    logic a, b, a_a, b_a, a_b, b_b, en, d;
    logic y_latch, y_fixed, y_first, y_empty, yl_a, yf_a, yl_b, yf_b, q;
    integer errors = 0;

    unit_latch ul (.op(op), .a(a), .b(b), .y(y_latch));
    unit_fixed uf (.op(op), .a(a), .b(b), .y(y_fixed));
    unit_first u1 (.op(op), .a(a), .b(b), .y(y_first));
    unit_empty ue (.op(op), .a(a), .b(b), .y(y_empty));
    unit_latch la (.op(op_a), .a(a_a), .b(b_a), .y(yl_a));
    unit_fixed fa (.op(op_a), .a(a_a), .b(b_a), .y(yf_a));
    unit_latch lb (.op(op_b), .a(a_b), .b(b_b), .y(yl_b));
    unit_fixed fb (.op(op_b), .a(a_b), .b(b_b), .y(yf_b));
    en_latch   el (.en(en), .d(d), .q(q));

    // One check: the four units on op, a, b, the two Try it runs and q.
    task automatic check(input logic [3:0] want, input logic [3:0] want_try,
                         input logic want_q);
        $display("%0t ns: op %b a %b b %b: y_latch %b y_fixed %b y_first %b y_empty %b; A %b %b; B %b %b; en %b d %b q %b",
                 $time, op, a, b, y_latch, y_fixed, y_first, y_empty, yl_a, yf_a, yl_b, yf_b, en, d, q);
        if ({y_latch, y_fixed, y_first, y_empty} !== want || {yl_a, yf_a, yl_b, yf_b} !== want_try
                || q !== want_q) begin
            $display("FAIL at %0t ns", $time);
            errors = errors + 1;
        end
    endtask

    initial begin
        $dumpfile("unit.vcd");
        $dumpvars(1, unit_tb);
        // 0 ns. Picture: AND of 1 and 1. A: OR of 1 and 0. B: AND of 1 and 0.
        op = 2'b00; a = 1'b1; b = 1'b1;
        op_a = 2'b01; a_a = 1'b1; b_a = 1'b0;
        op_b = 2'b00; a_b = 1'b1; b_b = 1'b0;
        en = 1'b1; d = 1'b1;
        #5 check(4'b1111, 4'b1100, 1'b1);
        // 10 ns. Picture: OR of 0 and 0. A and B: op 11, no case item.
        #5 op = 2'b01; a = 1'b0; b = 1'b0;
        op_a = 2'b11; op_b = 2'b11;
        d = 1'b0;
        #5 check(4'b0000, 4'b1000, 1'b0);
        // 20 ns. Picture: XOR of 1 and 0. A and B: b rises; the latch holds.
        #5 op = 2'b10; a = 1'b1; b = 1'b0;
        b_a = 1'b1; b_b = 1'b1;
        en = 1'b0;
        #5 check(4'b1111, 4'b1000, 1'b0);
        // 30 ns. Picture: op 11, no case item; y_latch keeps the XOR's 1.
        #5 op = 2'b11;
        d = 1'b1;
        #5 check(4'b1001, 4'b1000, 1'b0);
        // 40 ns. Picture: a falls (b is already 0); y_latch still 1.
        #5 a = 1'b0;
        en = 1'b1;
        #5 check(4'b1001, 4'b1000, 1'b1);
        // 50 ns. Picture: back to op 00, AND of 0 and 1.
        #5 op = 2'b00; b = 1'b1;
        #5 check(4'b0000, 4'b1000, 1'b1);
        #5;  // 60 ns: the run ends
        if (errors == 0)
            $display("PASS: y_latch and y_empty 1 0 1 1 1 0, y_fixed and y_first 1 0 1 0 0 0; A 1 1 1 against 1 0 0; B 0 0 0 against 0 0 0; q follows d while en is 1, holds while en is 0");
        $finish;
    end
endmodule
