// Self-checking bench: both detectors on one clock and one input x.
// CLK is 1 for the first 5 ns of every 10 ns and rises at 10, 20, ..., 70 ns,
// so cycle k runs from 10k to 10k + 10 ns (cycle 0 from 0 ns). x takes the
// cycle's input at the edge that starts the cycle (cycle 0's at 0 ns), with a
// nonblocking assignment, so each register copies the input of the cycle that
// is ending. Inputs, cycles 0 to 7: 0, 1, 1, 1, 0, 1, 1, 0.
// It prints every cycle, checks every state and output at 10k + 5 ns, and
// prints PASS only when all hold.
`timescale 1ns / 1ns
module detectors_tb;
    logic       clk = 1'b1;
    logic       x = 1'b0;
    logic       s_mealy, y_mealy, y_moore;
    logic [1:0] s_moore;
    integer     errors = 0;

    localparam logic [7:0] IN      = 8'b01101110;  // bit k is cycle k's input
    localparam logic [7:0] S_MEALY = 8'b11011100;  // S1 in cycles 2, 3, 4, 6, 7
    localparam logic [7:0] Y_MEALY = 8'b01001100;  // high in cycles 2, 3, 6
    localparam logic [7:0] Y_MOORE = 8'b10011000;  // high in cycles 3, 4, 7
    localparam logic [15:0] S_MOORE = 16'b10_01_00_10_10_01_00_00;  // cycle 7 first: C B A C C B A A

    mealy_detector mealy (.clk(clk), .x(x), .state(s_mealy), .y(y_mealy));
    moore_detector moore (.clk(clk), .x(x), .state(s_moore), .y(y_moore));

    initial begin
        repeat (7) begin
            #5 clk = 1'b0;
            #5 clk = 1'b1;
        end
        #5 clk = 1'b0;
    end

    initial begin : drive
        integer k;
        x = IN[0];
        for (k = 1; k < 8; k = k + 1) begin
            @(posedge clk);
            x <= IN[k];
        end
    end

    initial begin : check
        integer k;
        $dumpfile("detectors.vcd");
        $dumpvars(0, detectors_tb);
        for (k = 0; k < 8; k = k + 1) begin
            #5;
            $display("cycle %0d (%0t ns): x=%b  Mealy state %b y=%b  Moore state %b y=%b",
                     k, $time, x, s_mealy, y_mealy, s_moore, y_moore);
            if (x !== IN[k] || s_mealy !== S_MEALY[k] || y_mealy !== Y_MEALY[k]
                || s_moore !== S_MOORE[2*k +: 2] || y_moore !== Y_MOORE[k]) begin
                $display("FAIL in cycle %0d", k);
                errors = errors + 1;
            end
            #5;
        end
        if (errors == 0) $display("PASS: Mealy y high in cycles 2, 3 and 6; Moore y high in cycles 3, 4 and 7");
        $finish;
    end
endmodule
