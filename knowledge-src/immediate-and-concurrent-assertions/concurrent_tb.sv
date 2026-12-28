module concurrent_tb;
  logic clk;
  logic req;
  logic ack;

  initial begin
    clk = 1'b0;
    req = 1'b0;
    ack = 1'b0;
  end
  always #5 clk = ~clk;

  // Every request must be answered two clock edges later.
  assert property (@(posedge clk) req |-> ##2 ack)
    else $display("t=%0t FAIL: no ack two edges after req", $time);

  initial begin
    @(negedge clk) req = 1'b1;
    @(negedge clk) req = 1'b0;
    @(negedge clk) ack = 1'b1;
    @(negedge clk) begin ack = 1'b0; req = 1'b1; end
    @(negedge clk) req = 1'b0;
    repeat (3) @(negedge clk);
    $display("done");
    $finish;
  end
endmodule
