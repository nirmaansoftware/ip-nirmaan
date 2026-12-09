`timescale 1ns/1ns
module only_a (
    input  wire a,
    input  wire b,
    output reg  y2
);
    always @(a) y2 = a & b;
endmodule
