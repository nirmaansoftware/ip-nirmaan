// A three-stage shift register written with =, for Check yourself question 2 (wrong on purpose).
`timescale 1ns/1ns
module chain_blocking (
    input  logic clk,
    input  logic d,
    output logic q1,
    output logic q2,
    output logic q3
);
    always_ff @(posedge clk) begin
        q1 = d;
        q2 = q1;
        q3 = q2;
    end
endmodule
