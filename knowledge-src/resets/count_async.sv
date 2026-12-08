`timescale 1ns/1ns
module count_async (
    input  logic       clk,
    input  logic       rst_n,
    output logic [3:0] q
);
    always_ff @(posedge clk or negedge rst_n)
        if (!rst_n) q <= 4'd0;
        else        q <= q + 4'd1;
endmodule
