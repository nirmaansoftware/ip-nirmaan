// Self-checking testbench for clock_path. The clock is 100 MHz (a 10 ns period),
// rising at 10 ns and 20 ns, high for 6 ns of every 10 (a 60% duty cycle).
// It prints every change, checks the times the lesson quotes, and prints PASS
// only when all of them hold.
`timescale 1ns / 1ns
module clock_path_tb;
    reg clk;
    reg d = 1'b1;
    wire a;
    wire y;
    wire b;
    integer errors = 0;

    initial clk = 1'b0;
    initial begin : clock
        #10;
        forever begin
            clk = 1'b1;
            #6;
            clk = 1'b0;
            #4;
        end
    end

    clock_path dut (.clk(clk), .d(d), .a(a), .y(y), .b(b));

    always @(clk) $display("%0t ns: CLK %s", $time, clk ? "rises" : "falls");
    always @(a) $display("%0t ns: A changes to %b", $time, a);
    always @(y) $display("%0t ns: Y changes to %b", $time, y);
    always @(b) $display("%0t ns: B changes to %b", $time, b);

    task expect_bits(input [2:0] want);
        if ({a, y, b} !== want) begin
            $display("FAIL at %0t ns: A Y B = %b%b%b, expected %b", $time, a, y, b, want);
            errors = errors + 1;
        end
    endtask

    initial begin
        $dumpfile("clock_path.vcd");
        $dumpvars(0, clock_path_tb);
        #13 expect_bits(3'b111);  // 3 ns after the edge: A has changed, Y has not
        #1  expect_bits(3'b111);  // 4 ns after the edge: Y still has its old value
        #2  expect_bits(3'b101);  // 6 ns after the edge: Y has settled at its new value
        #4  expect_bits(3'b101);  // 20 ns, the next edge: B has not changed yet
        #2  expect_bits(3'b100);  // 22 ns: B has copied Y
        #3;
        if (errors == 0) $display("PASS: A at 11 ns, Y at 15 ns, B at 21 ns");
        $finish;
    end
endmodule
