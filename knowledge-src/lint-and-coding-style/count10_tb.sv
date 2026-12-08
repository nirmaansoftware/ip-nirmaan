`timescale 1ns/1ns
module count10_tb;
  logic clk, rst_n, last, last_r;
  logic [3:0] count, count_r;
  int bad = 0;

  count10 dut (.clk(clk), .rst_n(rst_n), .en(1'b1), .count(count), .last(last));
  count_right fixed (.clk(clk), .rst_n(rst_n), .en(1'b1), .count(count_r), .last(last_r));

  initial clk = 1'b0;
  always #5 clk = ~clk;

  initial begin
    rst_n = 1'b0;
    #2 rst_n = 1'b1;
    for (int k = 0; k < 12; k++) begin
      $display("%0t ns: count %0d, last %0d", $time, count, last);
      if (count != 4'(k % 11) || last != (k == 9)) bad++;
      if (count_r != 4'(k % 10) || last_r != (k == 9)) bad++;
      @(posedge clk); #1;
    end
    if (bad == 0) $display("PASS: count10 went 0 to 10, then 0; count_right went 0 to 9, then 0");
    else $display("FAIL: %0d values differ", bad);
    $finish;
  end
endmodule
