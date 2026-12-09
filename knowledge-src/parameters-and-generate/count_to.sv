`timescale 1ns/1ns
module count_to #(
    parameter  int MAX = 64,
    localparam int W   = $clog2(MAX + 1)
) (
    input  logic         clk,
    input  logic         rst_n,
    output logic [W-1:0] count
);
    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n)
            count <= '0;
        else if (count == W'(MAX))
            count <= '0;
        else
            count <= count + 1'b1;
    end
endmodule
