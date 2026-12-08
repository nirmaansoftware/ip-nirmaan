// One flip-flop and a gate that reads it: the time step drawn by knowledge_draw.py event-queue.
`timescale 1ns/1ns
module delta_ff (
    input  wire clk,
    input  wire d,
    output reg  q,
    output wire y
);
    initial q = 1'b0;
    assign y = q ^ d;
    always @(posedge clk) begin
        q <= d;
        $display("%0t ns block runs: q=%b", $time, q);
        $strobe("%0t ns end of step: q=%b y=%b", $time, q, y);
    end
endmodule
