module flaky_tb;
  logic       clk;
  logic       tick;
  logic [3:0] count;   // never reset: the planted bug

  initial begin
    clk = 1'b0;
    tick = 1'b0;
  end
  always #5 clk = ~clk;

  always @(posedge clk) if (tick) count <= count + 4'd1;

  initial begin
    @(negedge clk) tick = 1'b1;
    repeat (3) @(negedge clk);
    tick = 1'b0;
    if (count == 4'd3) $display("PASS count is 3");
    else               $display("FAIL count is %0d, want 3", count);
    $finish;
  end
endmodule
