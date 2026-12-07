// A synchronous binary counter: a WIDTH-bit register whose D inputs come from
// an adder that adds one to q. Every flip-flop shares the clock, so all the
// bits change together, 1 ns after each rising edge (a teaching model, not a
// real process). The sum keeps WIDTH bits, so all ones wraps to zero.
`timescale 1ns / 1ns
module sync_counter #(
    parameter int WIDTH = 4,
    parameter logic [WIDTH-1:0] START = '0
) (
    input  logic             clk,
    output logic [WIDTH-1:0] q
);
    initial q = START;

    always @(posedge clk) q <= #1 q + 1'b1;
endmodule
