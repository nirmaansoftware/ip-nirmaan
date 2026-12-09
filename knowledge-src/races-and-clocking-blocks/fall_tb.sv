`timescale 1ns/1ns
module fall_tb;
    logic clk;
    logic d = 1'b0;
    logic q;
    logic [2:0] seen;

    dff u_dff (.clk(clk), .d(d), .q(q));

    initial clk = 1'b0;
    always #5 clk = ~clk;

    initial begin
        @(negedge clk) d = 1'b1;
        @(negedge clk) d = 1'b0;
    end

    initial begin
        @(posedge clk) #1 seen[2] = q;
        @(posedge clk) #1 seen[1] = q;
        @(posedge clk) #1 seen[0] = q;
        if (seen === 3'b010) $display("PASS: q 0, 1, 0");
        else $display("FAIL: q %b", seen);
        $finish;
    end
endmodule
