`timescale 1ns/1ns
module count_none (
    input  logic       clk,
    output logic [3:0] q
);
    always_ff @(posedge clk)
        q <= q + 4'd1;
endmodule
