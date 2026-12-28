`timescale 1ns/1ns
module fifo_tb;
  logic [7:0] mem [4];
  logic [1:0] wp, rp;
  int         count, sent, got;
  bit         check_on;

  // one write; the planted bug lets a fifth item in
  task automatic put(input logic [7:0] data);
    if (count <= 4) begin                 // should be: count < 4
      mem[wp] = data;
      wp = wp + 2'd1;
      count = count + 1;
      sent = sent + 1;
    end
    if (check_on && count > 4)
      $display("t=%0t CHECK: %0d items in a buffer of 4, writing %0d", $time, count, data);
  endtask

  initial begin
    check_on = $test$plusargs("CHECK") != 0;
    wp = 2'd0;
    rp = 2'd0;
    count = 0;
    sent = 0;
    got = 0;
    for (int i = 1; i <= 5; i++) begin
      #10;
      put(8'(i));
    end
    #500;
    while (count > 0) begin
      #10;
      got = got + 1;
      if (mem[rp] != 8'(got))
        $display("t=%0t FAIL: item %0d read as %0d", $time, got, mem[rp]);
      rp = rp + 2'd1;
      count = count - 1;
    end
    $display("done, %0d sent, %0d read", sent, got);
    $finish;
  end
endmodule
