// A flip-flop built from two D latches back to back. The master is open
// while clk is 0 and the slave while clk is 1, so one is always closed.
// m is the master's output, which feeds the slave. No delay.
`timescale 1ns / 1ns
module master_slave (
    input  logic clk,
    input  logic d,
    output logic m,
    output logic q
);
    d_latch master (.en(~clk), .d(d), .q(m));
    d_latch slave  (.en(clk),  .d(m), .q(q));
endmodule
