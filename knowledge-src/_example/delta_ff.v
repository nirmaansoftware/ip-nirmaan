// One flip-flop and a gate that reads it: the time step drawn by knowledge_draw.py event-queue.
// A reset at the first edge gives q its start value, so q has one driver.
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
            $display("%0t ns block runs: q=%b", $time, q);
            $strobe("%0t ns end of step: q=%b y=%b", $time, q, y);
        end
    end
endmodule
