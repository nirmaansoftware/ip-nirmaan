module sample_tb;
  logic       clk;
  logic       valid;
  logic       ready;
  logic [1:0] id;

  initial begin
    clk = 1'b0;
    valid = 1'b0;
    ready = 1'b0;
    id = 2'd0;
  end
  always #5 clk = ~clk;

  covergroup every_edge @(posedge clk);
    who: coverpoint id;
  endgroup

  covergroup on_transfer @(posedge clk iff (valid && ready));
    who: coverpoint id;
  endgroup

  every_edge e = new;
  on_transfer t = new;

  initial begin
    @(negedge clk) begin valid = 1'b1; id = 2'd1; end
    @(negedge clk) ready = 1'b1;
    @(negedge clk) begin valid = 1'b0; ready = 1'b0; id = 2'd2; end
    @(negedge clk) id = 2'd3;
    @(negedge clk);
    $display("every edge %0.1f, transfers only %0.1f", e.get_inst_coverage(), t.get_inst_coverage());
    $finish;
  end
endmodule
