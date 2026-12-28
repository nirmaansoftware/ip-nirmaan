`timescale 1ns/1ns
// Values the page states without showing a run, and the Check yourself
// answers (not shown on the page).
module checks_tb;
  logic       s;
  logic [3:0] out, expected;
  logic [3:0] q2, q3;
  logic       q1_ne, q1_cne;
  bit   [3:0] two;  // keeps only 0 and 1

  assign q2 = s ? 4'b0110 : 4'b0110;
  assign q3 = s ? 4'b1010 : 4'b1001;

  initial begin
    s = 1'bx; out = 4'b10x1; expected = 4'b1001;
    q1_ne = (out != expected); q1_cne = (out !== expected);
    two = 4'b1xz1;
    #1 $display("x & 1 = %b, x | 0 = %b", 1'bx & 1'b1, 1'bx | 1'b0);
    $display("1xz1 kept in 0 and 1: %b", two);
    $display("Q1: != %b, !== %b; Q2: %b; Q3: %b", q1_ne, q1_cne, q2, q3);
    if (q1_ne === 1'bx && q1_cne === 1'b1 && q2 === 4'b0110 && q3 === 4'b10xx
        && two === 4'b1001)
      $display("PASS");
    else
      $display("FAIL");
    $finish;
  end
endmodule
