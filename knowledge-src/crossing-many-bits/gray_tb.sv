module gray_tb;
  // sample while some bits have already changed and others have not
  task automatic sample(input string name, input logic [3:0] was, input logic [3:0] now);
    logic [15:0] seen;
    logic [3:0]  value;
    seen = '0;
    for (int m = 0; m < 16; m++) begin
      value = (now & 4'(m)) | (was & ~4'(m));
      seen[value] = 1'b1;
    end
    $display("%s %b to %b: %0d different values can be sampled", name, was, now, $countones(seen));
  endtask

  initial begin
    sample("binary", 4'd7, 4'd8);
    sample("gray  ", 4'd7 ^ (4'd7 >> 1), 4'd8 ^ (4'd8 >> 1));
    $finish;
  end
endmodule
