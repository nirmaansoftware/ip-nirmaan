`timescale 1ns/1ns
module mixed (
    input  wire clk,
    input  wire a,
    input  wire b,
    output wire y1,
    output reg  q,
    output reg  y2
);
    assign #3 y1 = a ^ b;
    initial q = 1'b1;
    always @(posedge clk) begin
        q <= a;
        $display("%0t ns: q gets %b", $time, a);
    end
    always @(a) y2 = a & b;
endmodule
