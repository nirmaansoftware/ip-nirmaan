`timescale 1ns/1ns
module counter_tb;
  logic       clk, rst, en;
  logic [3:0] count;     // from the design
  logic [3:0] expected;  // from the reference model
  logic [3:0] prev;      // count one edge ago: a flip-flop fed by count
  int         checks, errors;

  counter dut (.clk(clk), .rst(rst), .en(en), .count(count));

  initial clk = 1'b0;
  always #5 clk = ~clk;  // rising edges at 5, 15, 25 ... ns

  // Reference model: 9 goes back to 0.
  always @(posedge clk)
    if (rst)     expected <= 4'd0;
    else if (en) expected <= (expected == 4'd9) ? 4'd0 : expected + 4'd1;

  always @(posedge clk) prev <= count;

  // Checker: at every falling edge, when nothing in the design changes.
  always @(negedge clk) begin
    checks <= checks + 1;
    if (count !== expected) begin
      errors <= errors + 1;
      $display("%0t ns: count=%0d expected=%0d MISMATCH (count was %0d)",
               $time, count, expected, prev);
    end
  end

  initial begin
    $dumpfile("counter.vcd");
    $dumpvars(0, counter_tb);
    checks = 0; errors = 0;
    rst = 1'b1; en = 1'b0;
    #10 rst = 1'b0; en = 1'b1;  // at the first falling edge
    #205;                       // to 215 ns: checks at 10 to 210 ns
    $display("checks=%0d errors=%0d %s", checks, errors,
             (checks > 0 && errors == 0) ? "PASS" : "FAIL");
    $finish;
  end
endmodule
