// A half adder: adds two one-bit numbers.
// sum is the low bit of a + b, carry is the high bit.
`timescale 1ns / 1ns
module half_adder (
    input  wire a,
    input  wire b,
    output wire sum,
    output wire carry
);
    assign sum   = a ^ b;
    assign carry = a & b;
endmodule
