`include "uvm_macros.svh"
module factory_tb;
  import uvm_pkg::*;

  class greeter extends uvm_component;
    `uvm_component_utils(greeter)
    int times = 1;
    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction
    virtual function string word();
      return "hello";
    endfunction
    function void build_phase(uvm_phase phase);
      super.build_phase(phase);
      if (!uvm_config_db#(int)::get(this, "", "times", times))
        `uvm_fatal("CFG", "times was not set")
    endfunction
    function void start_of_simulation_phase(uvm_phase phase);
      repeat (times) `uvm_info("GREET", word(), UVM_LOW)
    endfunction
  endclass

  class loud_greeter extends greeter;
    `uvm_component_utils(loud_greeter)
    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction
    virtual function string word();
      return "HELLO";
    endfunction
  endclass

  class swap_test extends uvm_test;
    `uvm_component_utils(swap_test)
    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction
    function void build_phase(uvm_phase phase);
      greeter g;
      super.build_phase(phase);
      greeter::type_id::set_type_override(loud_greeter::get_type());
      uvm_config_db#(int)::set(this, "g", "times", 2);
      g = greeter::type_id::create("g", this);   // asks for a greeter
    endfunction
  endclass

  initial run_test("swap_test");
endmodule
