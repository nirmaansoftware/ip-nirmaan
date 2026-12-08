// Self-checking testbench for Check yourself questions 1 and 2 on
// /knowledge/blocking-and-nonblocking/. clk starts at 0 and rises at 5, 15,
// 25, 35, 45 and 55 ns. d is 0 at the first three edges, which clears both
// three-stage chains to 000, then 1 at the edge at 35 ns only, then 0. The
// bench checks q1 q2 q3 of both chains after the edges at 35, 45 and 55 ns and
// prints PASS only when all of them hold. Nothing is drawn from this run.
`timescale 1ns/1ns
module chain_tb;
    logic clk;
    logic d = 1'b0;
    logic [2:0] nb, bl;
    integer errors = 0;

    chain_nonblocking cn (.clk(clk), .d(d), .q1(nb[2]), .q2(nb[1]), .q3(nb[0]));
    chain_blocking    cb (.clk(clk), .d(d), .q1(bl[2]), .q2(bl[1]), .q3(bl[0]));

    initial clk = 1'b0;
    always #5 clk = ~clk;

    task automatic expect_words(input logic [2:0] want_nb, input logic [2:0] want_bl);
        $display("%0t ns: <= chain %b, = chain %b", $time, nb, bl);
        if (nb !== want_nb || bl !== want_bl) begin
            $display("FAIL at %0t ns: expected %b and %b", $time, want_nb, want_bl);
            errors = errors + 1;
        end
    endtask

    initial begin
        #30 d = 1'b1;
        #10 d = 1'b0;
    end

    initial begin
        #34 expect_words(3'b000, 3'b000);  // just before the edge at 35 ns
        #2  expect_words(3'b100, 3'b111);  // after it
        #10 expect_words(3'b010, 3'b000);  // after the edge at 45 ns
        #10 expect_words(3'b001, 3'b000);  // after the edge at 55 ns
        if (errors == 0)
            $display("PASS: <= chain 100, 010, 001; = chain 111 after the first edge");
        $finish;
    end
endmodule
