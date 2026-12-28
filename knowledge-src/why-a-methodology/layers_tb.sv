`include "uvm_macros.svh"
module layers_tb;
  import uvm_pkg::*;

  // Every part says its own name as it is built.
  class my_sequencer extends uvm_sequencer #(uvm_sequence_item);
    `uvm_component_utils(my_sequencer)
    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction
    function void build_phase(uvm_phase phase);
      super.build_phase(phase);
      `uvm_info("BUILD", get_full_name(), UVM_LOW)
    endfunction
  endclass

  class my_driver extends uvm_driver #(uvm_sequence_item);
    `uvm_component_utils(my_driver)
    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction
    function void build_phase(uvm_phase phase);
      super.build_phase(phase);
      `uvm_info("BUILD", get_full_name(), UVM_LOW)
    endfunction
  endclass

  class my_monitor extends uvm_monitor;
    `uvm_component_utils(my_monitor)
    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction
    function void build_phase(uvm_phase phase);
      super.build_phase(phase);
      `uvm_info("BUILD", get_full_name(), UVM_LOW)
    endfunction
  endclass

  class my_scoreboard extends uvm_scoreboard;
    `uvm_component_utils(my_scoreboard)
    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction
    function void build_phase(uvm_phase phase);
      super.build_phase(phase);
      `uvm_info("BUILD", get_full_name(), UVM_LOW)
    endfunction
  endclass

  class my_agent extends uvm_agent;
    `uvm_component_utils(my_agent)
    my_sequencer sqr;
    my_driver drv;
    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction
    function void build_phase(uvm_phase phase);
      super.build_phase(phase);
      `uvm_info("BUILD", get_full_name(), UVM_LOW)
      sqr = my_sequencer::type_id::create("sequencer", this);
      drv = my_driver::type_id::create("driver", this);
      void'(my_monitor::type_id::create("monitor", this));
    endfunction
    function void connect_phase(uvm_phase phase);
      drv.seq_item_port.connect(sqr.seq_item_export);
    endfunction
  endclass

  class my_env extends uvm_env;
    `uvm_component_utils(my_env)
    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction
    function void build_phase(uvm_phase phase);
      super.build_phase(phase);
      `uvm_info("BUILD", get_full_name(), UVM_LOW)
      void'(my_agent::type_id::create("agent", this));
      void'(my_scoreboard::type_id::create("scoreboard", this));
    endfunction
  endclass

  class base_test extends uvm_test;
    `uvm_component_utils(base_test)
    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction
    function void build_phase(uvm_phase phase);
      super.build_phase(phase);
      void'(my_env::type_id::create("env", this));
    endfunction
  endclass

  initial run_test("base_test");
endmodule
