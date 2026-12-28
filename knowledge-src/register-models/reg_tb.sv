`include "uvm_macros.svh"
module reg_tb;
  import uvm_pkg::*;

  class ctrl_reg extends uvm_reg;
    `uvm_object_utils(ctrl_reg)
    uvm_reg_field enable;
    function new(string name = "ctrl_reg");
      super.new(name, 8, UVM_NO_COVERAGE);
    endfunction
    function void build();
      enable = uvm_reg_field::type_id::create("enable");
      // parent, width, lowest bit, access, volatile, reset value,
      // has reset, is random, individually accessible
      enable.configure(this, 1, 0, "RW", 0, 1'b0, 1, 0, 0);
    endfunction
  endclass

  class chip_regs extends uvm_reg_block;
    `uvm_object_utils(chip_regs)
    ctrl_reg ctrl;
    function new(string name = "chip_regs");
      super.new(name, UVM_NO_COVERAGE);
    endfunction
    function void build();
      ctrl = ctrl_reg::type_id::create("ctrl");
      ctrl.configure(this);
      ctrl.build();
      default_map = create_map("map", 0, 1, UVM_LITTLE_ENDIAN);
      default_map.add_reg(ctrl, 0, "RW");     // offset 0
    endfunction
  endclass

  class reg_test extends uvm_test;
    `uvm_component_utils(reg_test)
    chip_regs regs;
    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction
    function void build_phase(uvm_phase phase);
      super.build_phase(phase);
      regs = chip_regs::type_id::create("regs");
      regs.build();
      regs.lock_model();
    endfunction
    task run_phase(uvm_phase phase);
      phase.raise_objection(this);
      regs.reset();
      `uvm_info("REG", $sformatf("after reset: %0d",
                regs.ctrl.get_mirrored_value()), UVM_LOW)
      void'(regs.ctrl.predict(8'h01));   // set the mirror to 1 by hand
      `uvm_info("REG", $sformatf("after predict: %0d",
                regs.ctrl.get_mirrored_value()), UVM_LOW)
      phase.drop_objection(this);
    endtask
  endclass

  initial run_test("reg_test");
endmodule
