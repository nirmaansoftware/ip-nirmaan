// The Moore detector: its output y is 1 when the last two inputs were 1.
// Three states in a 2-bit state register: A (00, no 1 yet), B (01, one 1),
// C (10, two or more 1s in a row). y is 1 in C only: it depends on the state
// alone. No delays: a teaching model. The register starts in A.
`timescale 1ns / 1ns
module moore_detector (
    input  logic       clk,
    input  logic       x,
    output logic [1:0] state,
    output logic       y
);
    localparam logic [1:0] A = 2'b00, B = 2'b01, C = 2'b10;
    logic [1:0] next;

    initial state = A;

    // Next-state logic: any 0 goes back to A; a 1 moves A to B and B or C to C.
    always_comb begin
        if (!x)              next = A;
        else if (state == A) next = B;
        else                 next = C;
    end

    // The state register: two flip-flops on one clock.
    always @(posedge clk) state <= next;

    // Output logic: from the state only.
    assign y = (state == C);
endmodule
