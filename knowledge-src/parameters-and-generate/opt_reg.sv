`timescale 1ns/1ns
module opt_reg #(
    parameter int N   = 4,
    parameter bit REG = 1'b1
) (
    input  logic         clk,
    input  logic         rst_n,
    input  logic [N-1:0] d,
    output logic [N-1:0] q
);
    if (REG) begin : gen_ff
        always_ff @(posedge clk or negedge rst_n) begin
            if (!rst_n) q <= '0;
            else        q <= d;
        end
    end else begin : gen_wire
        assign q = d;
    end
endmodule
