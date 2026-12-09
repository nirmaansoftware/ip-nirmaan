`timescale 1ns/1ns
module pick_tb;
    logic       d;
    logic [1:0] sel;
    logic       y;

    pick #(.N(1)) dut (.d(d), .sel(sel), .y(y));

    initial begin
        d   = 1'b1;
        sel = 2'b00;
        #1 $display("N = 1: AW = %0d, sel has %0d bits, y = %b", dut.AW, $bits(dut.sel), y);
    end
endmodule
