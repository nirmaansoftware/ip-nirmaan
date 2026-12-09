// Self-checking bench for Try it: crossing.sv with presses at other times.
// Same clock and reset as crossing_tb.sv (rising edges at 10, 20, 30 ns and on;
// rst_n low until 15 ns). Clock k runs from the edge at 10k ns to the edge at
// 10(k + 1) ns; its inputs are set 2 ns after its first edge and held to its end.
// req, tick in clocks 1 to 8: 10, 01, 10, 11, 10, 01, 01, 10. The bench prints
// each clock just before its last edge, checks the state, go and walk just after
// each edge from 20 to 90 ns (GO 0, STOPPING 1, WALK 2, ENDING 3) and prints
// PASS only when all hold. No delays.
`timescale 1ns/1ns
module try_tb;
    logic clk, rst_n, req, tick, go, walk;
    integer errors = 0;

    localparam logic [7:0]  REQ   = 8'b10011101;  // bit k-1 is clock k's req
    localparam logic [7:0]  TICK  = 8'b01101010;  // bit k-1 is clock k's tick
    localparam logic [15:0] AFTER = 16'b01_00_00_11_11_10_10_01;  // clock 8 first

    crossing dut (.clk(clk), .rst_n(rst_n), .req(req), .tick(tick), .go(go), .walk(walk));

    initial begin
        clk = 1'b0;
        #5;
        forever #5 clk = ~clk;
    end

    initial begin
        rst_n = 1'b0; req = 1'b0; tick = 1'b0;
        #15 rst_n = 1'b1;
    end

    initial begin : drive
        integer i;
        #2;
        for (i = 0; i < 8; i = i + 1) begin
            #10 {req, tick} = {REQ[i], TICK[i]};  // 12, 22, ..., 82 ns
        end
    end

    initial begin : check
        integer i;
        $dumpfile("try.vcd");
        $dumpvars(0, try_tb);
        #19;
        for (i = 0; i < 8; i = i + 1) begin
            $display("clock %0d (%0t ns): state %0d, req=%b tick=%b, next %0d",
                     i + 1, $time, dut.state, req, tick, dut.next);
            #2;
            if (dut.state !== AFTER[2*i +: 2] || go !== (dut.state == 2'd0)
                || walk !== (dut.state == 2'd2)) begin
                $display("FAIL after the edge at %0t ns", $time - 1);
                errors = errors + 1;
            end
            #8;
        end
        if (errors == 0) $display("PASS: states after the edges at 20 to 90 ns: 1, 2, 2, 3, 3, 0, 0, 1");
        $finish;
    end
endmodule
