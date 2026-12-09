`timescale 1ns/1ps
module clk_ps;
    logic clk;

    initial clk = 1'b0;
    always #2.5 clk = ~clk;

    always @(posedge clk)
        $display("clk rises at %0.1f ns", $realtime);

    initial #20 $finish;
endmodule
