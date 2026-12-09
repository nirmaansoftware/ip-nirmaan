// A flip-flop and a gate that reads it. A reset at the first edge gives q its start value.
`timescale 1ns/1ns
module delta_ff (
    input  wire clk,
    input  wire rst,
    input  wire d,
    output reg  q,
    output wire y
);
    assign y = q ^ d;
    always @(posedge clk) begin
        if (rst) begin
            q <= 1'b0;
        end else begin
            q <= d;
            $display("%0t ns $display in the block: q=%b", $time, q);
            $strobe("%0t ns $strobe: q=%b y=%b", $time, q, y);
        end
    end
endmodule
