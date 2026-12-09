`timescale 1ns/1ns
module swap_nonblocking (
    input  logic       clk,
    input  logic       load,
    output logic [3:0] a,
    output logic [3:0] b
);
    always_ff @(posedge clk) begin
        if (load) begin
            a <= 4'd3;
            b <= 4'd5;
        end else begin
            a <= b;
            b <= a;
        end
    end
endmodule
