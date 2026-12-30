module group_tb;
  logic       clk;
  logic       write;
  logic [3:0] len;

  initial begin
    clk = 1'b0;
    write = 1'b0;
    len = 4'd0;
  end
  always #5 clk = ~clk;

  covergroup cg @(posedge clk);
    kind: coverpoint write {
      bins rd = {0};
      bins wr = {1};
    }
    size: coverpoint len {
      bins single = {0};
      bins short_b = {[1:3]};
      bins long_b = {[4:15]};
    }
    both: cross kind, size;
  endgroup

  cg c = new;

  initial begin
    @(negedge clk) begin write = 1'b0; len = 4'd0; end
    @(negedge clk) begin write = 1'b0; len = 4'd2; end
    @(negedge clk) begin write = 1'b1; len = 4'd0; end
    @(negedge clk) begin write = 1'b0; len = 4'd7; end
    @(negedge clk);
    $display("coverage %0.1f percent", c.get_inst_coverage());
    $finish;
  end
endmodule
