interface stream_if (input logic clk);
  logic       valid;
  logic [7:0] data;
endinterface

module vif_tb;
  logic clk;
  initial begin
    clk = 0;
    forever #5 clk = ~clk;
  end

  stream_if bus (.clk(clk));

  class Driver;
    virtual stream_if vif;   // a handle to a real interface

    function new(virtual stream_if new_vif);
      vif = new_vif;
    endfunction

    task send(logic [7:0] value);
      @(negedge vif.clk);
      vif.valid = 1;
      vif.data  = value;
      @(negedge vif.clk);
      vif.valid = 0;
    endtask
  endclass

  always @(posedge clk)
    if (bus.valid) $display("monitor saw %h at time %0t", bus.data, $time);

  initial begin
    Driver d;
    d = new(bus);
    bus.valid = 0;
    d.send(8'hA5);
    d.send(8'h3C);
    $finish;
  end
endmodule
