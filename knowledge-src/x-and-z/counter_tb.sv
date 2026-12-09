`timescale 1ns/1ns
// RESET = 0: the bench never pulses rst (the bug this run shows).
// RESET = 1: rst is 1 until 10 ns.
module counter_tb;
  parameter bit RESET = 1'b0;
  logic       clk, rst, en;
  logic [3:0] count;     // from the design
  logic [3:0] expected;  // from the reference model
  logic       ne, cne;   // the two compares
  int         checks, ne_errors, cne_errors;

  counter dut (.clk(clk), .rst(rst), .en(en), .count(count));

  assign ne  = (count != expected);
  assign cne = (count !== expected);

  initial clk = 1'b0;
  always #5 clk = ~clk;  // rising edges at 5, 15, 25 ... ns

  // Reference model: starts at 0, as a reset counter does.
  initial expected = 4'd0;
  always @(posedge clk)
    if (rst)     expected <= 4'd0;
    else if (en) expected <= (expected == 4'd9) ? 4'd0 : expected + 4'd1;

  // Two checkers at every falling edge: one reads ne, one cne.
  always @(negedge clk) begin
    checks <= checks + 1;
    if (ne)  ne_errors  <= ne_errors + 1;
    if (cne) cne_errors <= cne_errors + 1;
  end

  initial begin
    $dumpfile(RESET ? "with_reset.vcd" : "no_reset.vcd");
    $dumpvars(0, counter_tb);
    checks = 0; ne_errors = 0; cne_errors = 0;
    rst = RESET; en = 1'b1;
    #10 rst = 1'b0;
    #95;  // to 105 ns: checks at 10 to 100 ns
    $display("checks=%0d, != errors %0d, !== errors %0d: %s", checks,
             ne_errors, cne_errors,
             (checks > 0 && ne_errors == 0 && cne_errors == 0) ? "PASS" : "FAIL");
    $finish;
  end
endmodule
