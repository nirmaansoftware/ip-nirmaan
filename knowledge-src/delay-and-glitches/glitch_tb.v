// Self-checking testbench for /knowledge/delay-and-glitches/. B and C stay 1;
// A falls at 10 ns and rises again at 20 ns.
// It prints every change, records when each signal rises and falls after the
// start-up (from 5 ns on), checks those times against the ones the lesson
// quotes, and prints PASS only when all of them hold.
`timescale 1ns / 1ns
module glitch_tb;
    reg a = 1'b1;
    reg b = 1'b1;
    reg c = 1'b1;
    wire an, p, q, r, f, g;
    time an_up, an_down, p_up, p_down, q_up, q_down, f_up, f_down;
    integer f_rises, f_falls, g_changes;
    integer errors;

    glitch_pair dut (.a(a), .b(b), .c(c), .an(an), .p(p), .q(q), .r(r), .f(f), .g(g));

    always @(a)  $display("%0t ns: A changes to %b", $time, a);
    always @(an) $display("%0t ns: A' changes to %b", $time, an);
    always @(p)  $display("%0t ns: AB changes to %b", $time, p);
    always @(q)  $display("%0t ns: A'C changes to %b", $time, q);
    always @(f)  $display("%0t ns: F changes to %b", $time, f);
    always @(r)  $display("%0t ns: BC changes to %b", $time, r);
    always @(g)  $display("%0t ns: G changes to %b", $time, g);

    // Edge times after the start-up, while the inputs move.
    always @(posedge an) if ($time >= 5) an_up <= $time;
    always @(negedge an) if ($time >= 5) an_down <= $time;
    always @(posedge p)  if ($time >= 5) p_up <= $time;
    always @(negedge p)  if ($time >= 5) p_down <= $time;
    always @(posedge q)  if ($time >= 5) q_up <= $time;
    always @(negedge q)  if ($time >= 5) q_down <= $time;
    always @(posedge f)  if ($time >= 5) begin f_up <= $time; f_rises <= f_rises + 1; end
    always @(negedge f)  if ($time >= 5) begin f_down <= $time; f_falls <= f_falls + 1; end
    always @(posedge g or negedge g) if ($time >= 5) g_changes <= g_changes + 1;

    task expect_time(input [8*8-1:0] name, input time got, input time want);
        if (got !== want) begin
            $display("FAIL: %0s at %0t ns, expected %0t ns", name, got, want);
            errors = errors + 1;
        end
    endtask

    initial begin
        errors = 0;
        f_rises = 0;
        f_falls = 0;
        g_changes = 0;
        $dumpfile("glitch.vcd");
        $dumpvars(0, glitch_tb);
        #10 a = 1'b0;  // 10 ns: A falls
        #10 a = 1'b1;  // 20 ns: A rises again
        #10;           // 30 ns: the end
        expect_time("A' up", an_up, 11);
        expect_time("AB down", p_down, 11);
        expect_time("A'C up", q_up, 12);
        expect_time("F down", f_down, 12);
        expect_time("F up", f_up, 13);
        expect_time("A' down", an_down, 21);
        expect_time("AB up", p_up, 21);
        expect_time("A'C down", q_down, 22);
        if (f_rises != 1 || f_falls != 1 || g_changes != 0 || f !== 1'b1 || g !== 1'b1 || r !== 1'b1) begin
            $display("FAIL: F rose %0d and fell %0d times, G changed %0d times, end values F=%b G=%b BC=%b",
                     f_rises, f_falls, g_changes, f, g, r);
            errors = errors + 1;
        end
        if (errors == 0)
            $display("PASS: F is 0 from 12 to 13 ns and 1 at every other time from 5 ns; G stays 1");
        $finish;
    end
endmodule
