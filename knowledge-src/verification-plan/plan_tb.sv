`timescale 1ns/1ns
// Four directed tests from the counter's verification plan, one after
// another. Each test prints one result line, and the plan reads those lines.
module plan_tb;
  parameter bit FIXED = 1'b0;  // 0: the design with the wrap bug; 1: fixed
  logic       clk, rst, en;
  logic [3:0] count;           // from the design
  logic [3:0] expected;        // from the reference model
  int         checks, errors;

  if (FIXED) begin : g_dut
    counter_fixed dut (.clk(clk), .rst(rst), .en(en), .count(count));
  end else begin : g_dut
    counter dut (.clk(clk), .rst(rst), .en(en), .count(count));
  end

  initial clk = 1'b0;
  always #5 clk = ~clk;        // rising edges at 5, 15, 25 ... ns

  // One clock cycle: set rst and en, wait through one rising edge to the
  // next falling edge, work out the expected value, then compare.
  task automatic cycle(input logic r, input logic e);
    rst = r; en = e;
    #10;
    if (r)      expected = 4'd0;  // reference model: count modulo 10
    else if (e) expected = (expected + 4'd1) % 4'd10;
    checks++;
    if (count !== expected) begin
      errors++;
      $display("%0t ns: count=%0d expected=%0d MISMATCH", $time, count, expected);
    end
  endtask

  task automatic report(input string name);
    $display("%s checks=%0d errors=%0d %s", name, checks, errors,
             (checks > 0 && errors == 0) ? "PASS" : "FAIL");
    checks = 0; errors = 0;
  endtask

  initial begin
    checks = 0; errors = 0;
    // t_reset (RST-01): reset, then two cycles with en = 0
    cycle(1, 0); repeat (2) cycle(0, 0);
    report("t_reset");
    // t_hold (EN-01): reset, count up to 4, then en = 0 for three cycles
    cycle(1, 0); repeat (4) cycle(0, 1); repeat (3) cycle(0, 0);
    report("t_hold");
    // t_count20 (UP-01, WRAP-01): reset, then 20 enabled edges
    cycle(1, 0); repeat (20) cycle(0, 1);
    report("t_count20");
    // t_reset_mid (RST-02, UP-01): reset, count up to 6, reset with
    // en = 1, then two more enabled edges
    cycle(1, 0); repeat (6) cycle(0, 1); cycle(1, 1); repeat (2) cycle(0, 1);
    report("t_reset_mid");
    $finish;
  end
endmodule
