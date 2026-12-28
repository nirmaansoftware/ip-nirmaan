module vacuous_tb;
  logic clk;
  logic req;
  logic ack;

  initial begin
    clk = 1'b0;
    req = 1'b0;
    ack = 1'b0;
  end
  always #5 clk = ~clk;

  // req is never raised below, so this can never fail.
  assert property (@(posedge clk) req |-> ##2 ack)
    else $display("t=%0t FAIL", $time);

  // Did the left side ever happen?
  cover property (@(posedge clk) req)
    $display("t=%0t req was seen", $time);

  initial begin
    repeat (6) @(negedge clk);
    $display("done");
    $finish;
  end
endmodule
