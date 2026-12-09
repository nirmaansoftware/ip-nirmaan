`timescale 1ns/1ns
// Two recalls from earlier lessons: a delay rounded to the time precision,
// and $display against $strobe after a nonblocking assignment.
module recall_tb;
  logic       clk;
  logic [3:0] count;

  initial clk = 1'b0;
  always #2.4 clk = ~clk;

  initial begin
    count <= 4'd3;
    @(posedge clk);
    $display("clk first rises at %0t ns", $time);
    count <= 4'd4;
    $display("$display: count=%0d", count);
    $strobe("$strobe: count=%0d", count);
    #1 $finish;
  end
endmodule
