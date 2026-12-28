`timescale 1ns/1ns
// Wrong on purpose: w_none has no driver, and w_two has two drivers
// that disagree. Lint reports UNDRIVEN for w_none only.
module x_table_tb;
  logic       s;
  logic [3:0] y;
  wire        w_one, w_two, w_none, g;

  assign y     = s ? 4'b0110 : 4'b0100;  // a multiplexer
  assign w_one = 1'b1;                   // one driver
  assign w_two = 1'b1;                   // two drivers
  assign w_two = 1'b0;
  assign g     = w_none & 1'b1;          // a gate reads the undriven wire

  initial begin
    $dumpfile("x_table.vcd");
    $dumpvars(0, x_table_tb);
    s = 1'b0;
    #10 s = 1'b1;
    #10 s = 1'bx;
    #10 $display("y=%b w_one=%b w_two=%b w_none=%b g=%b",
                 y, w_one, w_two, w_none, g);
    $display("x & 0 = %b, x | 1 = %b", 1'bx & 1'b0, 1'bx | 1'b1);
    $display("0x11 != 0111 is %b, 0x11 !== 0111 is %b",
             4'b0x11 != 4'b0111, 4'b0x11 !== 4'b0111);
    $display("1x01 != 0000 is %b", 4'b1x01 != 4'b0000);
    if (y === 4'b01x0 && w_two === 1'bx && w_none === 1'bz && g === 1'bx)
      $display("PASS");
    else
      $display("FAIL");
    $finish;
  end
endmodule
