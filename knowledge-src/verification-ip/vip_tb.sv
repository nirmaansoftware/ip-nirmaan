`include "uvm_macros.svh"
module vip_tb;
  import uvm_pkg::*;

  class piece extends uvm_component;
    `uvm_component_utils(piece)
    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction
  endclass

  class bus_agent extends uvm_agent;
    `uvm_component_utils(bus_agent)
    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction
    function void build_phase(uvm_phase phase);
      piece p;
      super.build_phase(phase);
      p = piece::type_id::create("monitor", this);
      if (get_is_active() == UVM_ACTIVE) begin
        p = piece::type_id::create("sequencer", this);
        p = piece::type_id::create("driver", this);
      end
    endfunction
    function void start_of_simulation_phase(uvm_phase phase);
      string list;
      uvm_component kids[$];
      get_children(kids);
      foreach (kids[i]) list = {list, " ", kids[i].get_name()};
      `uvm_info("AGENT", {get_name(), " has:", list}, UVM_LOW)
    endfunction
  endclass

  class two_agent_test extends uvm_test;
    `uvm_component_utils(two_agent_test)
    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction
    function void build_phase(uvm_phase phase);
      bus_agent a;
      super.build_phase(phase);
      uvm_config_db#(int)::set(this, "watcher", "is_active", UVM_PASSIVE);
      a = bus_agent::type_id::create("talker", this);
      a = bus_agent::type_id::create("watcher", this);
    endfunction
  endclass

  initial run_test("two_agent_test");
endmodule
