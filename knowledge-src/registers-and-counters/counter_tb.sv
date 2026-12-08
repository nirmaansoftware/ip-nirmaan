// Self-checking testbench for /knowledge/registers-and-counters/: the register
// with a load enable, and the counters. clk is 0 until 10 ns, then rises at
// 10, 20 and 30 ns, high for 5 ns each time. On that one clock:
//   rg: a 4-bit register with a load enable, holding 0110, d = 1010
//       (Check yourself question 1): load 0 at 10 ns, 1 at 20 ns, 0 at 30 ns
//   c3: a 3-bit synchronous counter from 110 (Check yourself question 2)
//   rw, sw: a 4-bit ripple counter and a 4-bit synchronous counter, both
//       from 1111 (stop 3, drawn side by side)
//   rq: a 4-bit ripple counter from 0011 (Check yourself question 3)
// The bench checks every value worked out by hand, and every change of both
// ripple counters with its time, and prints PASS only when all of them hold.
// The run ends at 38 ns, before a fourth edge.
`timescale 1ns / 1ns
module counter_tb;
    logic clk = 1'b0;
    logic load = 1'b0;
    logic [3:0] d = 4'b1010;
    logic [3:0] q_rg, q_rw, q_sw, q_rq;
    logic [2:0] q_c3;
    integer errors = 0;
    integer seen_w = 0, seen_q = 0;
    logic wrong;

    load_register  #(.WIDTH(4), .START(4'b0110)) rg (.clk(clk), .load(load), .d(d), .q(q_rg));
    sync_counter   #(.WIDTH(3), .START(3'b110))  c3 (.clk(clk), .q(q_c3));
    ripple_counter #(.START(4'b1111))            rw (.clk(clk), .q(q_rw));
    sync_counter   #(.WIDTH(4), .START(4'b1111)) sw (.clk(clk), .q(q_sw));
    ripple_counter #(.START(4'b0011))            rq (.clk(clk), .q(q_rq));

    initial begin : clock
        #10;
        repeat (3) begin
            clk = 1'b1;
            #5 clk = 1'b0;
            #5;
        end
    end

    // Every change of each ripple counter after 0 ns, in order: time and new value.
    localparam int NW = 7, NQ = 6;
    localparam time WHEN_W [NW] = '{11, 12, 13, 14, 21, 31, 32};
    localparam logic [3:0] WHAT_W [NW] = '{4'b1110, 4'b1100, 4'b1000, 4'b0000, 4'b0001, 4'b0000,
                                          4'b0010};
    localparam time WHEN_Q [NQ] = '{11, 12, 13, 21, 31, 32};
    localparam logic [3:0] WHAT_Q [NQ] = '{4'b0010, 4'b0000, 4'b0100, 4'b0101, 4'b0100, 4'b0110};

    initial forever @(q_rw) begin
        $display("%0t ns: ripple counter rw shows %b", $time, q_rw);
        if (seen_w >= NW || $time != WHEN_W[seen_w] || q_rw !== WHAT_W[seen_w]) wrong = 1'b1;
        seen_w = seen_w + 1;
    end
    initial forever @(q_rq) begin
        $display("%0t ns: ripple counter rq shows %b", $time, q_rq);
        if (seen_q >= NQ || $time != WHEN_Q[seen_q] || q_rq !== WHAT_Q[seen_q]) wrong = 1'b1;
        seen_q = seen_q + 1;
    end
    initial forever @(q_sw) $display("%0t ns: synchronous counter sw shows %b", $time, q_sw);

    task automatic expect_values(input logic [3:0] want_rg, input logic [2:0] want_c3,
                                 input logic [3:0] want_sw);
        $display("%0t ns: register %b, c3 %b, sw %b", $time, q_rg, q_c3, q_sw);
        if (q_rg !== want_rg || q_c3 !== want_c3 || q_sw !== want_sw) begin
            $display("FAIL at %0t ns: expected register %b, c3 %b, sw %b", $time, want_rg, want_c3, want_sw);
            errors = errors + 1;
        end
    endtask

    initial begin
        $dumpfile("counter.vcd");
        $dumpvars(0, counter_tb);
        #15 expect_values(4'b0110, 3'b111, 4'b0000);  // 15 ns: load 0 at the edge: 0110 kept
        load = 1'b1;                                   // load 1010 at the edge at 20 ns
        #10 expect_values(4'b1010, 3'b000, 4'b0001);  // 25 ns: loaded; c3 wrapped 111 to 000
        load = 1'b0;
        d = 4'b0001;                                   // load 0 again: keep 1010
        #10 expect_values(4'b1010, 3'b001, 4'b0010);  // 35 ns: c3 holds 001 after three edges
        #3;                                            // 38 ns: the run ends
        if (wrong === 1'b1 || seen_w != NW || seen_q != NQ) begin
            $display("FAIL: a ripple counter changed at a time or to a value not worked out");
            errors = errors + 1;
        end
        if (errors == 0)
            $display("PASS: register kept 0110, loaded 1010, kept it; c3 110 111 000 001; ripple from 1111 through 1110 1100 1000 to 0000; ripple from 0011 through 0010 0000 to 0100; all 13 ripple changes");
        $finish;
    end
endmodule
