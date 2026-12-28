`include "uvm_macros.svh"
module layers_tb;
  import uvm_pkg::*;

  // Every component says its own name as it is built.
  class part extends uvm_component;
    `uvm_component_utils(part)
    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction
    function void build_phase(uvm_phase phase);
      `uvm_info("BUILD", get_full_name(), UVM_LOW)
    endfunction
  endclass

  class agent extends part;
    `uvm_component_utils(agent)
    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction
    function void build_phase(uvm_phase phase);
      part p;
      super.build_phase(phase);
      p = part::type_id::create("sequencer", this);
      p = part::type_id::create("driver", this);
      p = part::type_id::create("monitor", this);
    endfunction
  endclass

  class env extends part;
    `uvm_component_utils(env)
    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction
    function void build_phase(uvm_phase phase);
      agent a;
      part s;
      super.build_phase(phase);
      a = agent::type_id::create("agent", this);
      s = part::type_id::create("scoreboard", this);
    endfunction
  endclass

  class base_test extends uvm_test;
    `uvm_component_utils(base_test)
    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction
    function void build_phase(uvm_phase phase);
      env e;
      e = env::type_id::create("env", this);
    endfunction
  endclass

  initial run_test("base_test");
endmodule
