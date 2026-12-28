module kinds_tb;
  logic clk;
  logic push;
  logic full;

  initial begin
    clk = 1'b0;
    push = 1'b0;
    full = 1'b0;
  end
  always #5 clk = ~clk;

  // A rule for whoever drives the block: never push when full.
  assume property (@(posedge clk) full |-> !push)
    else $display("t=%0t assume broken: push while full", $time);

  // A rule for the block: after a push into the last slot it says full.
  assert property (@(posedge clk) push |=> full)
    else $display("t=%0t assert broken: not full", $time);

  // Something we want to see happen at least once.
  cover property (@(posedge clk) push ##1 full)
    $display("t=%0t cover hit: the block filled up", $time);

  initial begin
    @(negedge clk) push = 1'b1;
    @(negedge clk) begin push = 1'b0; full = 1'b1; end
    @(negedge clk) push = 1'b1;           // the testbench breaks its own rule
    @(negedge clk) push = 1'b0;
    repeat (2) @(negedge clk);
    $display("done");
    $finish;
  end
endmodule
