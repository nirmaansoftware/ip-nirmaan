// Self-checking bench: two copies of det.sv on one clock and one input x,
// ov with OVERLAP = 1 and non with OVERLAP = 0. clk rises at 10, 20, 30 ns
// and every 10 ns after, so column c of the run starts at the edge at 10c ns
// (column 0 at 0 ns). x takes column c's value at that edge, with a
// nonblocking assignment, so each register takes the value of the column
// that is ending. Four stored runs, each a reset column (rst_n low across an
// edge), one column per input, then a column with x back to 0:
//   0 ns:   1, 1, 0, 1, 1, 0, 1, 0         (the page's picture)
//   100 ns: 0, 1, 1, 1, 0, 1, 1, 0, 1, 0   (Try it, run 1)
//   220 ns: 1, 1, 0, 1, 1, 1, 0, 1, 0      (Try it, run 2)
//   330 ns: 1, 1, 0, 0, 1, 1, 0, 1, 0      (Try it, run 3)
// It checks both states (S0 0, S1 1, S11 2, S110 3, S1101 4), both found
// outputs and both registered outputs (found_q, which must equal found) 2 ns
// into every column, and prints PASS only when all hold.
`timescale 1ns/1ns
module det_tb;
    logic clk, rst_n, x, found_ov, found_non, fq_ov, fq_non;
    integer errors = 0;

    localparam int COLS = 44;  // columns 0 to 43, 0 to 430 ns
    // Bit c is column c (written column 43 first).
    localparam logic [COLS-1:0] X = 44'b00101100110001011101100010110111000010110110;
    localparam logic [3*COLS-1:0] S_OV =
        132'b000_100_011_010_001_000_011_010_001_000_000_000_100_011_010_010_100_011_010_001_000_000_000_100_011_010_100_011_010_010_001_000_000_000_000_100_011_010_100_011_010_001_000_000;
    localparam logic [3*COLS-1:0] S_NON =
        132'b000_100_011_010_001_000_011_010_001_000_000_000_100_011_010_001_100_011_010_001_000_000_000_001_000_001_100_011_010_010_001_000_000_000_000_001_000_001_100_011_010_001_000_000;

    det #(.OVERLAP(1'b1)) ov  (.clk(clk), .rst_n(rst_n), .x(x), .found(found_ov), .found_q(fq_ov));
    det #(.OVERLAP(1'b0)) non (.clk(clk), .rst_n(rst_n), .x(x), .found(found_non), .found_q(fq_non));

    initial begin
        clk = 1'b0;
        #5;
        forever #5 clk = ~clk;
    end

    initial begin
        rst_n = 1'b0;
        #15 rst_n = 1'b1;   // 15 ns
        #80 rst_n = 1'b0;   // 95 ns
        #20 rst_n = 1'b1;   // 115 ns
        #100 rst_n = 1'b0;  // 215 ns
        #20 rst_n = 1'b1;   // 235 ns
        #90 rst_n = 1'b0;   // 325 ns
        #20 rst_n = 1'b1;   // 345 ns
    end

    initial begin : drive
        integer c;
        x = X[0];
        for (c = 1; c < COLS; c = c + 1) begin
            @(posedge clk);
            x <= X[c];
        end
    end

    initial begin : check
        integer c;
        $dumpfile("det.vcd");
        $dumpvars(0, det_tb);
        for (c = 0; c < COLS; c = c + 1) begin
            #2;
            $display("%0t ns: x=%b ov %0d found %b, non %0d found %b",
                     $time, x, ov.state, found_ov, non.state, found_non);
            if (x !== X[c] || ov.state !== S_OV[3*c +: 3] || non.state !== S_NON[3*c +: 3]
                || found_ov !== (S_OV[3*c +: 3] == 3'd4) || found_non !== (S_NON[3*c +: 3] == 3'd4)
                || fq_ov !== found_ov || fq_non !== found_non) begin
                $display("FAIL in column %0d", c);
                errors = errors + 1;
            end
            #8;
        end
        if (errors == 0) $display("PASS: ov finds 1101 7 times, non 5 times; found_q equals found in every column");
        $finish;
    end
endmodule
