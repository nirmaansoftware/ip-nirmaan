module reset_tb;
  logic clk;
  logic rst_n;
  logic valid;
  logic ready;

  initial begin
    clk = 1'b0;
    rst_n = 1'b0;
    valid = 1'b1;
    ready = 1'b0;
  end
  always #5 clk = ~clk;

  // While a sender is waiting, it must keep valid high.
  assert property (@(posedge clk) valid && !ready |=> valid)
    else $display("t=%0t plain: valid dropped", $time);

  assert property (@(posedge clk) disable iff (!rst_n) valid && !ready |=> valid)
    else $display("t=%0t with disable iff: valid dropped", $time);

  initial begin
    @(negedge clk) valid = 1'b0;          // dropped while in reset
    @(negedge clk) rst_n = 1'b1;
    @(negedge clk) valid = 1'b1;
    @(negedge clk) valid = 1'b0;          // dropped after reset: a real bug
    repeat (2) @(negedge clk);
    $display("done");
    $finish;
  end
endmodule
