`timescale 1ns/1ns
module count_to_tb;
    logic       clk;
    logic       rst_n;
    logic [6:0] count;
    int         top = 0;

    count_to #(.MAX(64)) dut (.clk(clk), .rst_n(rst_n), .count(count));

    initial clk = 1'b0;
    always #5 clk = ~clk;

    initial begin
        rst_n = 1'b0;
        #12 rst_n = 1'b1;
        repeat (64) begin
            @(posedge clk);
            #1 if (int'(count) > top) top = int'(count);
        end
        @(posedge clk);
        #1;
        if (top == 64 && count == 7'd0) $display("PASS: count reached %0d, then went back to %0d", top, count);
        else                            $display("FAIL: top %0d, then %0d", top, count);
        $finish;
    end
endmodule
