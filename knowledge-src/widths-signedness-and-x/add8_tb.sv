`timescale 1ns/1ns
module add8_tb;
  logic [7:0] a, b, sum8;
  logic [8:0] sum9;
  int errors = 0;

  add8 dut (.a(a), .b(b), .sum8(sum8), .sum9(sum9));

  task automatic check(input logic [8:0] want9, input logic [7:0] want8);
    $display("%0t ns: a=%0d b=%0d sum9=%0d sum8=%0d", $time, a, b, sum9, sum8);
    if (sum9 !== want9 || sum8 !== want8) begin
      $display("FAIL: expected sum9=%0d sum8=%0d", want9, want8);
      errors++;
    end
  endtask

  initial begin
    $dumpfile("add8.vcd");
    $dumpvars(0, add8_tb);
    a = 8'd200;
    b = 8'd20;
    #5 check(9'd220, 8'd220);
    #5 b = 8'd56;
    #5 check(9'd256, 8'd0);
    #5 b = 8'd100;
    #5 check(9'd300, 8'd44);
    #5 if (errors == 0) $display("PASS: 200 + 20, 56, 100 gives 220, 256, 300 in 9 bits and 220, 0, 44 in 8");
    $finish;
  end
endmodule
