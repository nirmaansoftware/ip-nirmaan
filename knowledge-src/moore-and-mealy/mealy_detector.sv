// The Mealy detector: its output y is 1 when the last two inputs were 1.
// Two states in a 1-bit state register: S0 (0, the last input was not 1)
// and S1 (1, the last input was 1). y is 1 in S1 while the present input is
// 1: it depends on the state and the input. No delays: a teaching model.
// The register starts in S0.
`timescale 1ns / 1ns
module mealy_detector (
    input  logic clk,
    input  logic x,
    output logic state,
    output logic y
);
    initial state = 1'b0;

    // Next-state logic: the next state is S1 exactly when the input is 1.
    // The state register: one flip-flop.
    always @(posedge clk) state <= x;

    // Output logic: from the state and the present input.
    assign y = state & x;
endmodule
