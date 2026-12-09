// Self-checking bench for crossing.sv: the recorded stimulus of the page's waveform.
// clk rises at 10, 20, 30 ns and every 10 ns after. rst_n is low from 0 to 15 ns, so
// the edge at 10 ns loads GO. req is 1 from 22 to 32 ns; tick from 42 to 52, 62 to 72
// and 82 to 92 ns. Every input changes 2 ns after an edge, between edges. The bench
// checks state, next, go and walk at chosen times (state as its number: GO 0,
// STOPPING 1, WALK 2, ENDING 3) and prints PASS only when all hold. No delays.
`timescale 1ns/1ns
module crossing_tb;
    logic clk, rst_n, req, tick, go, walk;
    integer errors = 0;

    crossing dut (.clk(clk), .rst_n(rst_n), .req(req), .tick(tick), .go(go), .walk(walk));

    initial begin
        clk = 1'b0;
        #5;
        forever #5 clk = ~clk;
    end

    initial begin
        rst_n = 1'b0; req = 1'b0; tick = 1'b0;
        #15 rst_n = 1'b1;
        #7  req = 1'b1;    // 22 ns
        #10 req = 1'b0;    // 32 ns
        #10 tick = 1'b1;   // 42 ns
        #10 tick = 1'b0;   // 52 ns
        #10 tick = 1'b1;   // 62 ns
        #10 tick = 1'b0;   // 72 ns
        #10 tick = 1'b1;   // 82 ns
        #10 tick = 1'b0;   // 92 ns
    end

    task automatic check(input logic [1:0] s, input logic [1:0] n, input logic g, input logic w);
        $display("%0t ns: req=%b tick=%b next=%0d state=%0d go=%b walk=%b",
                 $time, req, tick, dut.next, dut.state, go, walk);
        if (dut.state !== s || dut.next !== n || go !== g || walk !== w) begin
            $display("FAIL at %0t ns", $time);
            errors = errors + 1;
        end
    endtask

    initial begin
        $dumpfile("crossing.vcd");
        $dumpvars(0, crossing_tb);
        #21 check(2'd0, 2'd0, 1'b1, 1'b0);  // 21 ns: GO; req still 0
        #2  check(2'd0, 2'd1, 1'b1, 1'b0);  // 23 ns: req is 1, so next is STOPPING; state still GO
        #8  check(2'd1, 2'd1, 1'b0, 1'b0);  // 31 ns: the edge at 30 ns took STOPPING
        #10 check(2'd1, 2'd1, 1'b0, 1'b0);  // 41 ns: tick was 0 at the edge at 40 ns: stay
        #2  check(2'd1, 2'd2, 1'b0, 1'b0);  // 43 ns: tick is 1, so next is WALK
        #8  check(2'd2, 2'd3, 1'b0, 1'b1);  // 51 ns: WALK from 50 ns; tick still 1, so next is ENDING
        #2  check(2'd2, 2'd2, 1'b0, 1'b1);  // 53 ns: tick fell at 52 ns, so next is WALK again
        #8  check(2'd2, 2'd2, 1'b0, 1'b1);  // 61 ns: the edge at 60 ns saw tick 0: still WALK
        #10 check(2'd3, 2'd0, 1'b0, 1'b0);  // 71 ns: ENDING from 70 ns; tick still 1, so next is GO
        #10 check(2'd3, 2'd3, 1'b0, 1'b0);  // 81 ns
        #10 check(2'd0, 2'd0, 1'b1, 1'b0);  // 91 ns: GO from 90 ns
        #4;
        if (errors == 0) $display("PASS: STOPPING at 30 ns, WALK at 50, ENDING at 70, GO at 90");
        $finish;
    end
endmodule
