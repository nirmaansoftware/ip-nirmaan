`timescale 1ns/1ns
module det #(
    parameter bit OVERLAP = 1'b1
) (
    input  logic clk,
    input  logic rst_n,
    input  logic x,
    output logic found,
    output logic found_q
);
    typedef enum logic [2:0] {S0, S1, S11, S110, S1101} state_t;
    state_t state, next;

    // State register
    always_ff @(posedge clk or negedge rst_n)
        if (!rst_n) state <= S0;
        else        state <= next;

    // Next state: the longest part of 1101 still matched
    always_comb begin
        next = state;
        case (state)
            S0:    if (x) next = S1;
            S1:    if (x) next = S11;   else next = S0;
            S11:   if (!x) next = S110;
            S110:  if (x) next = S1101; else next = S0;
            S1101: if (!x)          next = S0;
                   else if (OVERLAP) next = S11;
                   else              next = S1;
            default:                 next = S0;
        endcase
    end

    // Output: decoded from the state alone (Moore)
    assign found = (state == S1101);

    // The same output, registered: loaded at each edge from next
    always_ff @(posedge clk or negedge rst_n)
        if (!rst_n) found_q <= 1'b0;
        else        found_q <= (next == S1101);
endmodule
