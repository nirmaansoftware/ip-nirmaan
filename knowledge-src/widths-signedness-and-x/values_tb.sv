`timescale 1ns/1ns
module values_tb;
  logic        [7:0]  a, b, sum8, n, s8, u8;
  logic        [8:0]  sum9;
  logic signed [3:0]  s4;
  logic        [3:0]  u4;
  logic signed [7:0]  d;
  logic        [15:0] total;
  int errors = 0;

  add8     adder (.a(a), .b(b), .sum8(sum8), .sum9(sum9));
  extend   ext (.s4(s4), .u4(u4), .s8(s8), .u8(u8));
  sign_fix fix (.n(n), .d(d), .total(total));

  task automatic widen(input logic [3:0] v, input logic [7:0] want_s, input logic [7:0] want_u);
    s4 = v;
    u4 = v;
    #1 $display("%b widened: signed %b (%0d), unsigned %b (%0d)", v, s8, $signed(s8), u8, u8);
    if (s8 !== want_s || u8 !== want_u) begin
      $display("FAIL: expected %b and %b", want_s, want_u);
      errors++;
    end
  endtask

  initial begin
    a = 8'd180;
    b = 8'd90;
    #1 $display("180 + 90: sum9=%0d sum8=%0d", sum9, sum8);
    if (sum9 !== 9'd270 || sum8 !== 8'd14) errors++;
    widen(4'b1010, 8'b1111_1010, 8'b0000_1010);
    widen(4'b0111, 8'b0000_0111, 8'b0000_0111);
    widen(4'b1001, 8'b1111_1001, 8'b0000_1001);
    n = 8'd10;
    d = -8'sd5;
    #1 $display("n=%0d d=%0d: sign_fix total=%0d (16'h%h)", n, d, total, total);
    if (total !== 16'd5) errors++;
    $display("d < n with n unsigned: %b; with both signed: %b", d < n, 9'(d) < $signed({1'b0, n}));
    if ((d < n) !== 1'b0 || (9'(d) < $signed({1'b0, n})) !== 1'b1) errors++;
    if (errors == 0) $display("PASS: 180 + 90 keeps 14; 1010, 0111, 1001 widened; sign_fix gives 5; -5 < 10 only when both are signed");
    else $display("FAIL: %0d errors", errors);
    $finish;
  end
endmodule
