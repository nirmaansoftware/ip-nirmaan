// Flip-flop A, then 4 ns of logic, then flip-flop B, all on one clock.
// Delays are a teaching model, not a real process: each flip-flop's Q changes
// 1 ns after a rising clock edge (clock-to-q), and the logic takes 4 ns.
`timescale 1ns / 1ns
module clock_path (
    input  wire clk,
    input  wire d,
    output reg  a,
    output wire y,
    output reg  b
);
    initial a = 1'b0;
    initial b = 1'b1;

    // Flip-flop A copies d at each rising edge.
    always @(posedge clk) a <= #1 d;

    // The logic between the flip-flops: an inverter that takes 4 ns.
    assign #4 y = ~a;

    // Flip-flop B copies the logic output at each rising edge.
    always @(posedge clk) b <= #1 y;
endmodule
