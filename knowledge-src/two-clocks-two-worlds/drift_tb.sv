module drift_tb;
  logic clk_a, clk_b;
  time  last_a;

  initial begin
    clk_a = 1'b0;
    clk_b = 1'b0;
    last_a = 0;
  end
  always #10 clk_a = ~clk_a;  // period 20
  always #13 clk_b = ~clk_b;  // period 26

  always @(posedge clk_a) last_a <= $time;

  initial begin
    repeat (6) begin
      @(posedge clk_b);
      $display("B edge at %0t comes %0t after the latest A edge", $time, $time - last_a);
    end
    $finish;
  end
endmodule
