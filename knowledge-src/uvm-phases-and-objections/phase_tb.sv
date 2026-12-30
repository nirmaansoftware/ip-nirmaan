`include "uvm_macros.svh"
module phase_tb;
  import uvm_pkg::*;

  class child extends uvm_component;
    `uvm_component_utils(child)
    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction
    function void build_phase(uvm_phase phase);
      super.build_phase(phase);
      `uvm_info("PH", "child build", UVM_LOW)
    endfunction
    function void connect_phase(uvm_phase phase);
      `uvm_info("PH", "child connect", UVM_LOW)
    endfunction
    task run_phase(uvm_phase phase);
      #50 `uvm_info("PH", "child finished late work", UVM_LOW)   // no objection
    endtask
  endclass

  class phase_test extends uvm_test;
    `uvm_component_utils(phase_test)
    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction
    function void build_phase(uvm_phase phase);
      child c;
      super.build_phase(phase);
      `uvm_info("PH", "test build", UVM_LOW)
      c = child::type_id::create("c", this);
    endfunction
    function void connect_phase(uvm_phase phase);
      `uvm_info("PH", "test connect", UVM_LOW)
    endfunction
    task run_phase(uvm_phase phase);
      phase.raise_objection(this);
      #20 `uvm_info("PH", "test drops its objection", UVM_LOW)
      phase.drop_objection(this);
    endtask
    function void report_phase(uvm_phase phase);
      `uvm_info("PH", "report", UVM_LOW)
    endfunction
  endclass

  initial run_test("phase_test");
endmodule
