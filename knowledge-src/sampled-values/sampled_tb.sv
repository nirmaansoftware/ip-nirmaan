module sampled_tb;
  logic clk;
  logic valid;

  initial begin
    clk = 1'b0;
    valid = 1'b0;
  end
  always #5 clk = ~clk;

  always @(posedge clk)
    $display("t=%0t valid=%b past=%b rose=%b fell=%b stable=%b",
             $time, $sampled(valid), $past(valid), $rose(valid), $fell(valid), $stable(valid));

  initial begin
    @(negedge clk) valid = 1'b1;
    @(negedge clk) ;
    @(negedge clk) valid = 1'b0;
    @(negedge clk) ;
    $finish;
  end
endmodule
