`timescale 1ns/1ns
module race_tb;
    logic clk;
    logic d1 = 1'b0;
    logic d2 = 1'b0;
    logic q1, q2;

    dff f1 (.clk(clk), .d(d1), .q(q1));
    dff f2 (.clk(clk), .d(d2), .q(q2));

    initial clk = 1'b0;
    always #5 clk = ~clk;

    initial begin
        @(posedge clk) d1 = 1'b1;
        @(posedge clk) d1 = 1'b0;
    end

    initial begin
        #5  d2 = 1'b1;
        #10 d2 = 1'b0;
    end

    initial begin
        $dumpfile("race.vcd");
        $dumpvars(0, race_tb);
        repeat (3) @(posedge clk) #1 $display("1 ns after an edge: q1 %b, q2 %b", q1, q2);
        $display("No check: a race has no single right answer");
        $finish;
    end
endmodule
