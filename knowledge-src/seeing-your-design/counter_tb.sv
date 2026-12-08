`timescale 1ns/1ns
module counter_tb;
    logic       clk;
    logic       rst_n;
    logic       en;
    logic [3:0] count;

    counter dut (
        .clk   (clk),
        .rst_n (rst_n),
        .en    (en),
        .count (count)
    );

    initial clk = 1'b0;
    always #5 clk = ~clk;

    initial begin
        $dumpfile("counter.vcd");
        $dumpvars(0, counter_tb);
        rst_n = 1'b0;
        en    = 1'b0;
        #12 rst_n = 1'b1;
        en = 1'b1;
        repeat (3) @(posedge clk);
        #7  en = 1'b0;
        #20 en = 1'b1;
        #18;
        if (count == 4'd5) $display("PASS: count is 5 at %0t ns", $time);
        else               $display("FAIL: count is %0d at %0t ns", count, $time);
        $finish;
    end
endmodule
