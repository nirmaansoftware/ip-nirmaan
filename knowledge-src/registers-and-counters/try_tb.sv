// Self-checking testbench for /knowledge/registers-and-counters/, "Try it".
// clk is 0 until 10 ns, then rises at 10, 20, 30 and 40 ns, high for 5 ns
// each time; mid is clk inverted, so it rises halfway between edges, when
// every register is steady, and the drawing steps there. On that one clock:
//   sa, sb, sc: three shift registers from 0000, with input bits
//               1, 1, 1, 0 / 0, 1, 0, 0 / 1, 0, 0, 1
//   c4: a 4-bit synchronous counter from 1101 (also the worked example)
// The bench prints the words while clk is 0 (checking that mid is 1 there),
// checks every one worked out by hand, and prints PASS only when all of them
// hold. Inputs change at 12, 22 and 32 ns, while clk is 1, well after the
// edge. The run ends at 48 ns, before a fifth edge.
`timescale 1ns / 1ns
module try_tb;
    logic clk = 1'b0;
    logic mid;
    logic in_a, in_b, in_c;
    logic [3:0] q_a, q_b, q_c, q_c4;
    integer errors = 0;

    shift_register sa (.clk(clk), .din(in_a), .q(q_a));
    shift_register sb (.clk(clk), .din(in_b), .q(q_b));
    shift_register sc (.clk(clk), .din(in_c), .q(q_c));
    sync_counter #(.WIDTH(4), .START(4'b1101)) c4 (.clk(clk), .q(q_c4));

    assign mid = ~clk;

    initial begin : clock
        #10;
        repeat (4) begin
            clk = 1'b1;
            #5 clk = 1'b0;
            #5;
        end
    end

    localparam logic [3:0] SEQ_A = 4'b1110, SEQ_B = 4'b0100, SEQ_C = 4'b1001;
    task automatic set_inputs(input integer k);
        in_a = SEQ_A[3 - k];
        in_b = SEQ_B[3 - k];
        in_c = SEQ_C[3 - k];
    endtask

    task automatic expect_words(input logic [3:0] want_a, input logic [3:0] want_b,
                                input logic [3:0] want_c, input logic [3:0] want_c4);
        $display("%0t ns: A %b, B %b, C %b, counter %b", $time, q_a, q_b, q_c, q_c4);
        if (mid !== 1'b1 || q_a !== want_a || q_b !== want_b || q_c !== want_c || q_c4 !== want_c4) begin
            $display("FAIL at %0t ns: expected %b %b %b %b", $time, want_a, want_b, want_c, want_c4);
            errors = errors + 1;
        end
    endtask

    initial begin
        $dumpfile("try.vcd");
        $dumpvars(0, try_tb);
        set_inputs(0);
        #5  expect_words(4'b0000, 4'b0000, 4'b0000, 4'b1101);  // 5 ns: before any edge
        #7  set_inputs(1);                                      // 12 ns
        #5  expect_words(4'b0001, 4'b0000, 4'b0001, 4'b1110);  // 17 ns
        #5  set_inputs(2);                                      // 22 ns
        #5  expect_words(4'b0011, 4'b0001, 4'b0010, 4'b1111);  // 27 ns
        #5  set_inputs(3);                                      // 32 ns
        #5  expect_words(4'b0111, 4'b0010, 4'b0100, 4'b0000);  // 37 ns: 1111 wrapped to 0000
        #10 expect_words(4'b1110, 4'b0100, 4'b1001, 4'b0001);  // 47 ns
        #1;                                                     // 48 ns: the run ends
        if (errors == 0)
            $display("PASS: A 1110, B 0100, C 1001 after four edges; counter 1101 1110 1111 0000 0001");
        $finish;
    end
endmodule
