// A D latch: while en is 1 the latch is open and q follows d;
// while en is 0 it is closed and q holds its last value. No delay.
`timescale 1ns / 1ns
module d_latch (
    input  logic en,
    input  logic d,
    output logic q
);
    always_latch begin
        if (en) q = d;
    end
endmodule
