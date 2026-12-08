`timescale 1ns/1ns
module mixed_tb;
    logic clk;
    logic a, b;
    logic y1, q, y2_rtl, y2_net, y2_comb;
    int   errors = 0;

    mixed      rtl  (.clk(clk), .a(a), .b(b), .y1(y1), .q(q), .y2(y2_rtl));
    only_a_net net  (.a(a), .b(b), .y2(y2_net));
    and_comb   comb (.a(a), .b(b), .y2(y2_comb));

    initial clk = 1'b0;
    always #5 clk = ~clk;

    task automatic check(input logic got, input logic want, input string name);
        if (got !== want) begin
            $display("FAIL %0t ns: %s = %b, expected %b", $time, name, got, want);
            errors++;
        end
    endtask

    task automatic check_y2(input logic rtl_want, input logic want);
        check(y2_rtl, rtl_want, "y2_rtl");
        check(y2_net, want, "y2_net");
        check(y2_comb, want, "y2_comb");
    endtask

    initial begin
        $dumpfile("mixed.vcd");
        $dumpvars(0, mixed_tb);
        // Nonblocking, b first: a and b change once every block waits, and b
        // is already 0 when a wakes mixed's y2 block (no race at 0 ns).
        b <= 1'b0; a <= 1'b1;
        #1 check_y2(1'b0, 1'b0); check(y1, 1'bx, "y1"); check(q, 1'b1, "q");
        #3 check(y1, 1'b1, "y1");
        #6 b <= 1'b1;
        #1 check_y2(1'b0, 1'b1); check(y1, 1'b1, "y1");
        #3 check(y1, 1'b0, "y1");
        #6 a <= 1'b0;
        #1 check_y2(1'b0, 1'b0); check(q, 1'b1, "q");
        #3 check(y1, 1'b1, "y1");
        #6 a <= 1'b1;
        #1 check_y2(1'b1, 1'b1); check(q, 1'b0, "q");
        #3 check(y1, 1'b0, "y1");
        #6 check(q, 1'b1, "q");
        if (errors == 0) $display("PASS");
        $finish;
    end
endmodule
