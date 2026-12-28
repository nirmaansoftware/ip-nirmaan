module reset_tb;
  logic clk, rst_in_n, q1, rst_out_n, run_clock;

  // assert at once, release on a clock edge
  always @(posedge clk or negedge rst_in_n) begin
    if (!rst_in_n) {rst_out_n, q1} <= 2'b00;
    else           {rst_out_n, q1} <= {q1, 1'b1};
  end

  initial begin
    clk = 1'b0; run_clock = 1'b0; rst_in_n = 1'b1;
    q1 = 1'b1; rst_out_n = 1'b1;
  end
  always #5 if (run_clock) clk = ~clk;

  always @(negedge rst_out_n) $display("t=%0t local reset active", $time);
  always @(posedge rst_out_n) $display("t=%0t local reset released", $time);

  initial begin
    #3 rst_in_n = 1'b0;                // no clock yet
    #20 run_clock = 1'b1;
    #24 rst_in_n = 1'b1;               // between edges
    $display("t=%0t outside reset released", $time);
    #40 $finish;
  end
endmodule
