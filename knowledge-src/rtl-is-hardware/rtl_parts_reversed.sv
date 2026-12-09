`timescale 1ns/1ns
module rtl_parts_reversed (
    input  logic clk,
    input  logic a,
    input  logic b,
    input  logic c,
    input  logic sel,
    output logic y,
    output logic q
);
    logic s;
    always_ff @(posedge clk) q <= y;
    assign y = sel ? s : c;
    assign s = a ^ b;
endmodule
