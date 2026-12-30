`include "uvm_macros.svh"
module score_tb;
  import uvm_pkg::*;

  class sum extends uvm_sequence_item;
    `uvm_object_utils(sum)
    int a, b, result;
    function new(string name = "sum");
      super.new(name);
    endfunction
  endclass

  // Stands in for a monitor: it publishes what it "saw".
  class monitor extends uvm_monitor;
    `uvm_component_utils(monitor)
    uvm_analysis_port #(sum) ap;
    function new(string name, uvm_component parent);
      super.new(name, parent);
      ap = new("ap", this);
    endfunction
    task run_phase(uvm_phase phase);
      int results[3] = '{3, 7, 12};      // the third one is wrong
      phase.raise_objection(this);
      for (int i = 0; i < 3; i++) begin
        sum t = sum::type_id::create("t");
        t.a = 2 * i + 1;
        t.b = 2 * i + 2;
        t.result = results[i];
        #10 ap.write(t);
      end
      phase.drop_objection(this);
    endtask
  endclass

  class scoreboard extends uvm_subscriber #(sum);
    `uvm_component_utils(scoreboard)
    int checks;
    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction
    function void write(sum t);
      checks++;
      if (t.result != t.a + t.b)
        `uvm_error("SCB", $sformatf("%0d + %0d gave %0d", t.a, t.b, t.result))
    endfunction
    function void report_phase(uvm_phase phase);
      `uvm_info("SCB", $sformatf("%0d checks", checks), UVM_LOW)
    endfunction
  endclass

  class score_test extends uvm_test;
    `uvm_component_utils(score_test)
    monitor mon;
    scoreboard scb;
    function new(string name, uvm_component parent);
      super.new(name, parent);
    endfunction
    function void build_phase(uvm_phase phase);
      super.build_phase(phase);
      mon = monitor::type_id::create("mon", this);
      scb = scoreboard::type_id::create("scb", this);
    endfunction
    function void connect_phase(uvm_phase phase);
      mon.ap.connect(scb.analysis_export);
    endfunction
  endclass

  initial run_test("score_test");
endmodule
