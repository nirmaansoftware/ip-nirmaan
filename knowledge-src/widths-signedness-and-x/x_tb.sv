`timescale 1ns/1ns
module x_tb;
  logic       r, and0, and1, or1, y;
  logic [1:0] inc;
  int errors = 0;

  x_demo dut (.r(r), .and0(and0), .and1(and1), .or1(or1), .inc(inc), .y(y));

  task automatic check(input logic w_and0, input logic w_and1, input logic w_or1,
                       input logic [1:0] w_inc, input logic w_y);
    $display("%0t ns: r=%b and0=%b and1=%b or1=%b inc=%b y=%b, r|0=%b", $time, r, and0, and1, or1, inc, y, r | 1'b0);
    if (and0 !== w_and0 || and1 !== w_and1 || or1 !== w_or1 || inc !== w_inc || y !== w_y
        || (r | 1'b0) !== r) begin
      $display("FAIL");
      errors++;
    end
  endtask

  initial begin
    $dumpfile("x.vcd");
    $dumpvars(0, x_tb);
    r = 1'bx;
    #5 check(1'b0, 1'bx, 1'b1, 2'bxx, 1'b0);
    $display("r === 1'bx: %b; r == 1'bx: %b", r === 1'bx, r == 1'bx);
    if ((r === 1'bx) !== 1'b1 || (r == 1'bx) !== 1'bx) errors++;
    #5 r = 1'b1;
    #5 check(1'b0, 1'b1, 1'b1, 2'd2, 1'b1);
    #5 r = 1'b0;
    #5 check(1'b0, 1'b0, 1'b1, 2'd1, 1'b0);
    #5 if (errors == 0) $display("PASS: with r = x, r & 0 = 0, r & 1 = x, r | 1 = 1, r | 0 = x, r + 1 = xx, if (r) gives y = 0; r === x is 1, r == x is x");
    $finish;
  end
endmodule
