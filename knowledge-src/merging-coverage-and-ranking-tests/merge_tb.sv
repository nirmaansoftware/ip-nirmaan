module merge_tb;
  logic clk;
  logic push, pop;
  int   level;

  initial begin
    clk = 1'b0;
    push = 1'b0;
    pop = 1'b0;
    level = 0;
  end
  always #5 clk = ~clk;

  always @(posedge clk) level <= level + int'(push && level < 4) - int'(pop && level > 0);

  full_seen:     cover property (@(posedge clk) level == 4);
  push_when_full: cover property (@(posedge clk) level == 4 && push);
  pop_when_empty: cover property (@(posedge clk) level == 0 && pop);
  both_at_once:  cover property (@(posedge clk) push && pop);

  initial begin
    if ($test$plusargs("FILL")) begin
      @(negedge clk) push = 1'b1;
      repeat (6) @(negedge clk);
    end else if ($test$plusargs("DRAIN")) begin
      @(negedge clk) pop = 1'b1;
      repeat (2) @(negedge clk);
    end else begin
      @(negedge clk) push = 1'b1;
      repeat (2) @(negedge clk);
    end
    $finish;
  end
endmodule
