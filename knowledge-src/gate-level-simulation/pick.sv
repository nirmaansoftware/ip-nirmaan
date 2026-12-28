`timescale 1ns/1ns
module pick (input wire sel, input wire a, input wire b, output reg y);
  always @* begin
    if (sel) y = a;
    else     y = b;    // an unknown sel also lands here
  end
endmodule
