// Self-checking bench for two netlists Yosys wrote from the one-hot crossing controller:
// onehot_net.v (synth as usual, so the fsm pass re-encoded it) and keep_net.v (from
// crossing_keep.sv, whose state register is marked fsm_encoding = "none"). Same clock and
// reset as encodings_tb.sv; req and tick are 1 from 22 ns on. At 33 ns the bench writes the
// illegal code 0000 into both state registers, and at 63 ns the illegal code 0101. It prints
// both registers just after each edge from 40 to 100 ns, checks them against the codes below,
// and prints PASS only when all hold.
`timescale 1ns/1ns
module net_tb;
    logic clk, rst_n, req, tick;
    logic go_o, walk_o, go_k, walk_k;
    integer errors = 0;
    // After the edges at 40, 50, ..., 100 ns, first code last
    localparam logic [27:0] ONEHOT = {4'b0101, 4'b1010, 4'b0101, 4'b1010, 4'b0000, 4'b0000, 4'b0000};
    localparam logic [27:0] KEEP   = {4'b1000, 4'b0100, 4'b0010, 4'b0001, 4'b0100, 4'b0010, 4'b0001};

    onehot_net on (.clk(clk), .rst_n(rst_n), .req(req), .tick(tick), .go(go_o), .walk(walk_o));
    keep_net   kp (.clk(clk), .rst_n(rst_n), .req(req), .tick(tick), .go(go_k), .walk(walk_k));

    initial begin
        clk = 1'b0;
        #5;
        forever #5 clk = ~clk;
    end

    task automatic check(input logic [3:0] o, input logic [3:0] k);
        $display("%0t ns: onehot_net %b (go %b, walk %b); keep_net %b (go %b, walk %b)",
                 $time, on.state, go_o, walk_o, kp.state, go_k, walk_k);
        if (on.state !== o || kp.state !== k) begin
            $display("FAIL at %0t ns", $time);
            errors = errors + 1;
        end
    endtask

    initial begin
        rst_n = 1'b0; req = 1'b0; tick = 1'b0;
        #15 rst_n = 1'b1;
        #7  req = 1'b1; tick = 1'b1;               // 22 ns
        #11 on.state = 4'b0000; kp.state = 4'b0000;  // 33 ns
        #8;                                          // 41 ns
        for (int i = 0; i < 7; i++) begin
            if (i == 3) begin
                #2 on.state = 4'b0101; kp.state = 4'b0101;  // 63 ns
                #8;                                          // 71 ns
            end else if (i > 0) #10;
            check(ONEHOT[4*i +: 4], KEEP[4*i +: 4]);
        end
        if (errors == 0) $display("PASS: onehot_net stays illegal; keep_net returns to GO at the next edge");
        $finish;
    end
endmodule
