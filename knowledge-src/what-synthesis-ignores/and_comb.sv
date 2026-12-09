`timescale 1ns/1ns
module and_comb (
    input  logic a,
    input  logic b,
    output logic y2
);
    always_comb y2 = a & b;
endmodule
