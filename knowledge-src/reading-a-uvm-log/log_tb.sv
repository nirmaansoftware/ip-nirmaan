`include "uvm_macros.svh"
module log_tb;
  import uvm_pkg::*;

  class log_test extends uvm_test;
    `uvm_component_utils(log_test)
    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction
    task run_phase(uvm_phase phase);
      phase.raise_objection(this);
      #10 `uvm_info("BUS", "write sent", UVM_LOW)
      `uvm_info("BUS", "every wire value", UVM_HIGH)
      #10 `uvm_warning("BUS", "response was slow")
      #10 `uvm_error("SCB", "data mismatch: expected 5, got 4")
      #10 `uvm_error("SCB", "data mismatch: expected 6, got 0")
      phase.drop_objection(this);
    endtask
  endclass

  initial run_test("log_test");
endmodule
