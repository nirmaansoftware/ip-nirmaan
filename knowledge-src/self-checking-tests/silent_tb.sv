`timescale 1ns/1ns
module silent_tb;
  logic       clk, rst, en;
  logic [3:0] count;     // from the design
  logic [3:0] expected;  // from the reference model
  int         checks, errors;
  logic       check_on;  // the checker runs only while this is 1

  counter dut (.clk(clk), .rst(rst), .en(en), .count(count));

  initial clk = 1'b0;
  always #5 clk = ~clk;  // rising edges at 5, 15, 25 ... ns

  // Reference model, written from the specification: count modulo 10.
  always @(posedge clk)
    if (rst)     expected <= 4'd0;
    else if (en) expected <= (expected + 4'd1) % 4'd10;

  // Checker: at every falling edge, but only while check_on is 1.
  always @(negedge clk) begin
    if (check_on) begin
      checks <= checks + 1;
      if (count !== expected) begin
        errors <= errors + 1;
        $display("%0t ns: count=%0d expected=%0d MISMATCH", $time, count, expected);
      end
    end
  end

  initial begin
    checks = 0; errors = 0;
    check_on = 1'b0;  // and nothing ever sets it to 1
    rst = 1'b1; en = 1'b0;
    #10 rst = 1'b0; en = 1'b1;  // at the first falling edge
    #205;                       // 20 more rising edges
    $display("checks=%0d errors=%0d %s", checks, errors,
             (checks > 0 && errors == 0) ? "PASS" : "FAIL");
    $finish;
  end
endmodule
