// Self-checking testbench for /knowledge/registers-and-counters/: the shift
// register of the central picture and of Check yourself. clk is 0 until
// 10 ns, then rises at 10, 20, 30 and 40 ns, high for 5 ns each time. Two
// shift registers start at 0000 and take four input bits, each set before its
// edge and changed only when clk falls:
//   sr (the central picture and the worked example): 1, 0, 1, 0
//   s5 (Check yourself question 5): 1, 1, 0, 1
// q0 to q3 are sr's four stages, drawn one per row. The bench checks the
// words just before and 2 ns after each edge, checks that every change comes
// exactly 1 ns after an edge, and prints PASS only when all of them hold.
// The run ends at 48 ns, before a fifth edge.
`timescale 1ns / 1ns
module shift_tb;
    logic clk = 1'b0;
    logic in_r, in_5;
    logic [3:0] q_r, q_5;
    logic q0, q1, q2, q3;
    integer errors = 0;
    time last_edge;
    logic late;

    shift_register sr (.clk(clk), .din(in_r), .q(q_r));
    shift_register s5 (.clk(clk), .din(in_5), .q(q_5));

    assign {q3, q2, q1, q0} = q_r;

    initial begin : clock
        #10;
        repeat (4) begin
            clk = 1'b1;
            #5 clk = 1'b0;
            #5;
        end
    end

    // The input bits for edge k (k = 0 to 3), first bit on the left.
    localparam logic [3:0] SEQ_R = 4'b1010, SEQ_5 = 4'b1101;
    task automatic set_inputs(input integer k);
        in_r = SEQ_R[3 - k];
        in_5 = SEQ_5[3 - k];
    endtask

    task automatic expect_words(input logic [3:0] want_r, input logic [3:0] want_5);
        if (q_r !== want_r || q_5 !== want_5) begin
            $display("FAIL at %0t ns: sr %b, s5 %b, expected %b %b", $time, q_r, q_5, want_r, want_5);
            errors = errors + 1;
        end
    endtask

    // Any change of a stage must come exactly 1 ns after a rising edge.
    initial forever @(posedge clk) last_edge = $time;
    initial forever @(q_r or q_5)
        if ($time != last_edge + 1) begin
            $display("FAIL at %0t ns: a stage changed, last edge %0t ns", $time, last_edge);
            late = 1'b1;
        end
    initial forever @(q_r or q_5)
        $display("%0t ns: sr %b, s5 %b", $time, q_r, q_5);

    initial begin
        $dumpfile("shift.vcd");
        $dumpvars(0, shift_tb);
        set_inputs(0);                       // 0 ns: the bits for the edge at 10 ns
        #10 expect_words(4'b0000, 4'b0000);  // 10 ns: at the edge, both still 0000
        #2  expect_words(4'b0001, 4'b0001);  // 12 ns: only stage 0 has taken the new 1
        #3  set_inputs(1);                   // 15 ns: clk falls
        #5  expect_words(4'b0001, 4'b0001);  // 20 ns: at the second edge, unchanged
        #2  expect_words(4'b0010, 4'b0011);  // 22 ns
        #3  set_inputs(2);                   // 25 ns
        #7  expect_words(4'b0101, 4'b0110);  // 32 ns
        #3  set_inputs(3);                   // 35 ns
        #7  expect_words(4'b1010, 4'b1101);  // 42 ns: four bits in
        #3  {in_r, in_5} = 2'b00;            // 45 ns: no more bits
        #3;                                  // 48 ns: the run ends
        expect_words(4'b1010, 4'b1101);
        if ({q3, q2, q1, q0} !== 4'b1010) errors = errors + 1;  // the four drawn stages
        if (late === 1'b1) errors = errors + 1;
        if (errors == 0)
            $display("PASS: sr 0001 0010 0101 1010, s5 1101 after four edges; every change 1 ns after an edge");
        $finish;
    end
endmodule
