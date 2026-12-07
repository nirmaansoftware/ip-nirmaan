// Self-checking testbench: tries all four inputs and compares
// total = {carry, sum} with a + b. It prints PASS only when every row matches.
`timescale 1ns / 1ns
module half_adder_tb;
    reg  a = 1'b0;
    reg  b = 1'b0;
    wire sum;
    wire carry;
    wire [1:0] total = {carry, sum};
    integer i;
    integer errors = 0;

    half_adder dut (.a(a), .b(b), .sum(sum), .carry(carry));

    initial begin
        $dumpfile("half_adder.vcd");
        $dumpvars(0, half_adder_tb);
        for (i = 0; i < 4; i = i + 1) begin
            {a, b} = i[1:0];
            #10;
            if (total !== a + b) begin
                $display("FAIL: a=%b b=%b gave total=%b", a, b, total);
                errors = errors + 1;
            end
        end
        if (errors == 0) $display("PASS: all 4 rows match a + b");
        $finish;
    end
endmodule
