`timescale 1ns/1ns
module pick #(
    parameter  int N  = 1,
    localparam int AW = $clog2(N)
) (
    input  logic [N-1:0]  d,
    input  logic [AW-1:0] sel,
    output logic          y
);
    assign y = d[sel];
endmodule
