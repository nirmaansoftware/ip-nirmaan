// Self-checking bench: the three encodings of the crossing controller side by side, with the
// same stimulus as the bench of Coding a state machine. clk rises at 10, 20, 30 ns and every
// 10 ns after; rst_n is low until 15 ns, so the edge at 10 ns loads GO. req is 1 from 22 to
// 32 ns; tick from 42 to 52, 62 to 72 and 82 to 92 ns. At every falling edge the bench prints
// the three state registers and checks that go and walk are the same in all three and match
// the expected state. PASS only when every check holds. No delays in the designs.
`timescale 1ns/1ns
module encodings_tb;
    logic clk, rst_n, req, tick;
    logic go_b, walk_b, go_g, walk_g, go_h, walk_h;
    integer errors = 0;
    // Expected state after the edges at 10, 20, ..., 90 ns: GO 0, STOPPING 1, WALK 2, ENDING 3
    localparam logic [17:0] EXPECT = {2'd0, 2'd3, 2'd3, 2'd2, 2'd2, 2'd1, 2'd1, 2'd0, 2'd0};

    crossing_binary bin  (.clk(clk), .rst_n(rst_n), .req(req), .tick(tick), .go(go_b), .walk(walk_b));
    crossing_gray   gray (.clk(clk), .rst_n(rst_n), .req(req), .tick(tick), .go(go_g), .walk(walk_g));
    crossing_onehot hot  (.clk(clk), .rst_n(rst_n), .req(req), .tick(tick), .go(go_h), .walk(walk_h));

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

    task automatic check(input logic [1:0] s);
        $display("%0t ns: binary %b, Gray %b, one-hot %b; go %b %b %b, walk %b %b %b",
                 $time, bin.state, gray.state, hot.state, go_b, go_g, go_h, walk_b, walk_g, walk_h);
        if (go_g !== go_b || go_h !== go_b || walk_g !== walk_b || walk_h !== walk_b
                || go_b !== (s == 2'd0) || walk_b !== (s == 2'd2)) begin
            $display("FAIL at %0t ns", $time);
            errors = errors + 1;
        end
    endtask

    initial begin
        $dumpfile("encodings.vcd");
        $dumpvars(0, encodings_tb);
        #15;
        for (int k = 0; k < 9; k++) begin
            check(EXPECT[2*k +: 2]);  // at 15, 25, ..., 95 ns: each falling edge
            #10;
        end
        if (errors == 0) $display("PASS: go and walk are the same in all three encodings");
        $finish;
    end
endmodule
