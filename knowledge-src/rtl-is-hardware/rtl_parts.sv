`timescale 1ns/1ns
module rtl_parts (
    input  logic clk,
    input  logic a,
    input  logic b,
    input  logic c,
    input  logic sel,
    output logic y,
    output logic q
);
    logic s;
    assign s = a ^ b;
    assign y = sel ? s : c;
    always_ff @(posedge clk) q <= y;
endmodule
