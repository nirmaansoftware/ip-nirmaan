`timescale 1ns/1ns
module rtl_parts_swapped (
    input  logic clk,
    input  logic a,
    input  logic b,
    input  logic c,
    input  logic sel,
    output logic y,
    output logic q
);
    logic s;
    assign y = sel ? s : c;
    assign s = a ^ b;
    always_ff @(posedge clk) q <= y;
endmodule
