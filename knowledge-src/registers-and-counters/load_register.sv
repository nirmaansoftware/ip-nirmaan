// A register with a load enable: WIDTH rising-edge D flip-flops on one
// clock. A multiplexer in front of each D picks the new word d when load is 1,
// or the flip-flop's own q when load is 0, so the register keeps its word.
// q shows the copy 1 ns after the edge (a teaching model, not a real process).
`timescale 1ns / 1ns
module load_register #(
    parameter int WIDTH = 4,
    parameter logic [WIDTH-1:0] START = '0
) (
    input  logic             clk,
    input  logic             load,
    input  logic [WIDTH-1:0] d,
    output logic [WIDTH-1:0] q
);
    initial q = START;

    always @(posedge clk) q <= #1 (load ? d : q);
endmodule
