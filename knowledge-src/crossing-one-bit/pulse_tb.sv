module pulse_tb;
  logic fast, slow;
  logic pulse, toggle;
  logic p1, p2, t1, t2, t3;
  int   sent, plain_seen, toggle_seen;

  initial begin
    fast = 1'b0; slow = 1'b0; pulse = 1'b0; toggle = 1'b0;
    p1 = 1'b0; p2 = 1'b0; t1 = 1'b0; t2 = 1'b0; t3 = 1'b0;
    sent = 0; plain_seen = 0; toggle_seen = 0;
  end
  always #5  fast = ~fast;    // period 10
  always #17 slow = ~slow;    // period 34

  // source: each pulse also flips a level
  always @(posedge fast) if (pulse) toggle <= ~toggle;

  // destination: two synchronizers side by side
  always @(posedge slow) begin
    p1 <= pulse;  p2 <= p1;
    t1 <= toggle; t2 <= t1; t3 <= t2;
    if (p2)       plain_seen  <= plain_seen + 1;
    if (t2 != t3) toggle_seen <= toggle_seen + 1;
  end

  initial begin
    repeat (8) begin
      repeat (10) @(negedge fast);
      pulse = 1'b1; sent = sent + 1;
      @(negedge fast) pulse = 1'b0;
    end
    repeat (20) @(negedge fast);
    $display("sent %0d, plain synchronizer saw %0d, toggle saw %0d", sent, plain_seen, toggle_seen);
    $finish;
  end
endmodule
