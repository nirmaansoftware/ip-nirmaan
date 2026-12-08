`timescale 1ns/1ns
module counter_tb;
    logic       clk;
    logic       rst;
    logic       en;
    logic [3:0] count;

    counter dut (.clk(clk), .rst(rst), .en(en), .count(count));

    // the clock generator
    initial clk = 1'b0;
    always #5 clk = ~clk;

    // reset
    initial begin
        rst = 1'b1;
        #12 rst = 1'b0;
    end

    // inputs
    initial begin
        en = 1'b0;
        #22 en = 1'b1;
        #30 en = 1'b0;
    end

    // the record, one look at count, and the end
    initial begin
        $dumpfile("counter.vcd");
        $dumpvars(0, counter_tb);
        #60;
        if (count == 4'd3) $display("PASS: count is 3 at %0t ns", $time);
        else               $display("FAIL: count is %0d at %0t ns", count, $time);
        $finish;
    end
endmodule
