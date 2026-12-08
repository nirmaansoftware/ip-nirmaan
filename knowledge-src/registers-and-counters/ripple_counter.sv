// A 4-bit ripple counter. Each bit is a rising-edge D flip-flop whose D is its
// own Q inverted, so it flips at every rising edge of its own clock. Bit 0 is
// clocked by clk; every other bit is clocked by the bit below it, inverted, so
// it flips when that bit falls from 1 to 0. Each flip-flop takes 1 ns (a
// teaching model, not a real process), so a carry ripples up one bit per ns.
`timescale 1ns / 1ns
module ripple_counter #(
    parameter logic [3:0] START = 4'b0000
) (
    input  logic       clk,
    output logic [3:0] q
);
    // Each bit gets its start value as it is declared, so nothing changes at
    // 0 ns: set by an initial block, a bit would change from x at 0 ns, and
    // the flip-flop above it would take that change as an edge.
    /* verilator lint_off PROCASSINIT */
    logic q0 = START[0];
    logic q1 = START[1];
    logic q2 = START[2];
    logic q3 = START[3];
    /* verilator lint_on PROCASSINIT */

    always @(posedge clk) q0 <= #1 ~q0;
    always @(posedge (~q0)) q1 <= #1 ~q1;
    always @(posedge (~q1)) q2 <= #1 ~q2;
    always @(posedge (~q2)) q3 <= #1 ~q3;

    assign q = {q3, q2, q1, q0};
endmodule
