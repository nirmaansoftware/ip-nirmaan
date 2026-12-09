`timescale 1ns/1ns
module round_tb;
    logic clk;
    time first, second;

    initial clk = 1'b0;
    always #3.6 clk = ~clk;

    initial begin
        @(posedge clk) first = $time;
        @(posedge clk) second = $time;
        if (first == 4 && second == 12) $display("PASS: rises at 4 and 12 ns, period 8 ns");
        else $display("FAIL: rises at %0t and %0t ns", first, second);
        $finish;
    end
endmodule
