`timescale 1ns/1ns
// The stored run for Try it: the same counter, with en held at 1 from 12 ns
// to 200 ns, so count passes 15 and wraps to 0. Self-checking: PASS only when
// count is 15 at 160 ns, 0 at 170 ns and 3 at 200 ns.
module wrap_tb;
    logic       clk;
    logic       rst_n;
    logic       en;
    logic [3:0] count;
    integer     errors = 0;

    counter dut (
        .clk   (clk),
        .rst_n (rst_n),
        .en    (en),
        .count (count)
    );

    initial clk = 1'b0;
    always #5 clk = ~clk;

    task automatic expect_count(input logic [3:0] want);
        if (count !== want) begin
            $display("FAIL: count is %0d at %0t ns, expected %0d", count, $time, want);
            errors = errors + 1;
        end
    endtask

    initial begin
        $dumpfile("wrap.vcd");
        $dumpvars(0, wrap_tb);
        rst_n = 1'b0;
        en    = 1'b0;
        #12 rst_n = 1'b1;
        en = 1'b1;
        #148 expect_count(4'd15);   // 160 ns
        #10  expect_count(4'd0);    // 170 ns: wrapped at the edge at 165 ns
        #30  expect_count(4'd3);    // 200 ns
        if (errors == 0) $display("PASS: count 15 at 160 ns, 0 at 170 ns, 3 at 200 ns");
        $finish;
    end
endmodule
