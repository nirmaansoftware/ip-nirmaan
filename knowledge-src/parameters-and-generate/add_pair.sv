`timescale 1ns/1ns
module add_pair (
    input  logic [7:0] a8,
    input  logic [7:0] b8,
    input  logic [2:0] a3,
    input  logic [2:0] b3,
    output logic [7:0] s8,
    output logic [2:0] s3,
    output logic       c8,
    output logic       c3
);
    addn #(.N(8)) u8 (.a(a8), .b(b8), .sum(s8), .cout(c8));
    addn #(.N(3)) u3 (.a(a3), .b(b3), .sum(s3), .cout(c3));
endmodule
