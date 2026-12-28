module sync_tb;
  logic clk, in_a, meta, synced;

  initial begin
    clk = 1'b0;
    in_a = 1'b0;
    meta = 1'b0;
    synced = 1'b0;
  end
  always #5 clk = ~clk;       // rising edges at 5, 15, 25, ...

  // the two-flop synchronizer
  always @(posedge clk) begin
    meta <= in_a;
    synced <= meta;
  end

  always @(synced) $display("t=%0t output follows: %b", $time, synced);

  initial begin
    #12 in_a = 1'b1;          // 3 before an edge
    $display("t=%0t input rises", $time);
    #22 in_a = 1'b0;          // 1 before an edge
    $display("t=%0t input falls", $time);
    #30 $finish;
  end
endmodule
