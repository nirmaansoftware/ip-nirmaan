`timescale 1ns/1ns
module iso_tb;
  reg power = 1, clamp = 0;
  wire out  = power ? 1'b1 : 1'bx;    // an unpowered block drives unknown
  wire seen = clamp ? 1'b0 : out;     // isolation cell on the boundary

  task show(input [8*12:1] what);
    #1 $display("%0s power=%b clamp=%b seen=%b", what, power, clamp, seen);
  endtask

  initial begin
    show("running");
    clamp = 1; show("clamp first");
    power = 0; show("then off");
    power = 1; show("on again");
    clamp = 0; show("released");
    power = 0; show("wrong order");
  end
endmodule
