// A rising-edge D flip-flop: at each rising edge of clk it copies d, and q
// shows the copy 1 ns later (the clock-to-q delay, a teaching model, not
// taken from a real chip). Between rising edges q holds. q starts at 0.
`timescale 1ns / 1ns
module d_flip_flop (
    input  logic clk,
    input  logic d,
    output logic q
);
    initial q = 1'b0;

    always @(posedge clk) q <= #1 d;
endmodule
