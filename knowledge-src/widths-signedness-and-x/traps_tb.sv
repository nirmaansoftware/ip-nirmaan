`timescale 1ns/1ns
module traps_tb;
  logic        [8:0]  s9;
  logic        [7:0]  n, keep8;
  logic signed [7:0]  d;
  logic        [15:0] total;

  drop_bit drop (.s9(s9), .keep8(keep8));
  sign_mix mix (.n(n), .d(d), .total(total));

  initial begin
    s9 = 9'd300;
    n = 8'd10;
    d = -8'sd5;
    #1 $display("s9=%0d (%b): keep8=%0d (%b)", s9, s9, keep8, keep8);
    $display("n=%0d d=%0d: sign_mix total=%0d (16'h%h)", n, d, total, total);
    if (keep8 === 8'd44 && total === 16'd261) $display("PASS: 300 kept as 44; 10 + (-5) read as 10 + 251 = 261");
    else $display("FAIL: keep8=%0d total=%0d", keep8, total);
    $finish;
  end
endmodule
