`include "uvm_macros.svh"
module seq_tb;
  import uvm_pkg::*;

  class item extends uvm_sequence_item;
    `uvm_object_utils(item)
    int value;
    function new(string name = "item");
      super.new(name);
    endfunction
  endclass

  class count_seq extends uvm_sequence #(item);
    `uvm_object_utils(count_seq)
    function new(string name = "count_seq");
      super.new(name);
    endfunction
    task body();
      for (int i = 1; i <= 3; i++) begin
        req = item::type_id::create("req");
        start_item(req);          // wait until the driver asks
        req.value = i * 10;
        finish_item(req);         // wait until the driver is done
        `uvm_info("SEQ", $sformatf("done with %0d", i * 10), UVM_LOW)
      end
    endtask
  endclass

  class driver extends uvm_driver #(item);
    `uvm_component_utils(driver)
    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction
    task run_phase(uvm_phase phase);
      forever begin
        seq_item_port.get_next_item(req);
        #10 `uvm_info("DRV", $sformatf("drove %0d", req.value), UVM_LOW)
        seq_item_port.item_done();
      end
    endtask
  endclass

  class seq_test extends uvm_test;
    `uvm_component_utils(seq_test)
    uvm_sequencer #(item) sqr;
    driver drv;
    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction
    function void build_phase(uvm_phase phase);
      super.build_phase(phase);
      sqr = uvm_sequencer#(item)::type_id::create("sqr", this);
      drv = driver::type_id::create("drv", this);
    endfunction
    function void connect_phase(uvm_phase phase);
      drv.seq_item_port.connect(sqr.seq_item_export);
    endfunction
    task run_phase(uvm_phase phase);
      count_seq s = count_seq::type_id::create("s");
      phase.raise_objection(this);
      s.start(sqr);
      phase.drop_objection(this);
    endtask
  endclass

  initial run_test("seq_test");
endmodule
