module afifo_tb;
  logic       wclk, rclk;
  logic [7:0] mem [4];
  logic [2:0] wbin, rbin;              // one bit wider than the address
  logic [2:0] wgray, rgray;
  logic [2:0] wq1, wq2;                // write pointer, seen by the reader
  logic [2:0] rq1, rq2;                // read pointer, seen by the writer
  logic       full, empty;
  int         next, expect_v, bad, blocked;

  function automatic logic [2:0] gray(input logic [2:0] b);
    return b ^ (b >> 1);
  endfunction

  assign full  = wgray == (rq2 ^ 3'b110);
  assign empty = rgray == wq2;

  initial begin
    wclk = 1'b0; rclk = 1'b0;
    wbin = '0; rbin = '0; wgray = '0; rgray = '0;
    wq1 = '0; wq2 = '0; rq1 = '0; rq2 = '0;
    next = 1; expect_v = 1; bad = 0; blocked = 0;
  end
  always #5  wclk = ~wclk;             // fast writer
  always #13 rclk = ~rclk;             // slow reader

  always @(posedge wclk) begin
    {rq2, rq1} <= {rq1, rgray};
    if (next <= 12 && !full) begin
      mem[wbin[1:0]] <= 8'(next);
      next <= next + 1;
      wbin <= wbin + 3'd1;
      wgray <= gray(wbin + 3'd1);
    end else if (next <= 12) blocked <= blocked + 1;
  end

  always @(posedge rclk) begin
    {wq2, wq1} <= {wq1, wgray};
    if (!empty) begin
      if (mem[rbin[1:0]] != 8'(expect_v)) bad <= bad + 1;
      expect_v <= expect_v + 1;
      rbin <= rbin + 3'd1;
      rgray <= gray(rbin + 3'd1);
    end
  end

  initial begin
    #600;
    $display("written %0d, read %0d, wrong %0d", next - 1, expect_v - 1, bad);
    $display("writer found the buffer full on %0d edges", blocked);
    $finish;
  end
endmodule
