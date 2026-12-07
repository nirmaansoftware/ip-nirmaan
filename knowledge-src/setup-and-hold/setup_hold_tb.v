// Self-checking testbench for /knowledge/setup-and-hold/. Three copies of two_paths,
// each on its own clock, of period 2.0, 2.5 and 4.0 ns, all rising at 0 ns, where FF1
// and FF3 launch new data. The bench prints the time of each signal's first rise (and
// of each clock's next rising edge), checks it against the time the lesson quotes, and
// prints PASS only when all 21 hold. It does not model the capturing flip-flops.
`timescale 1ns / 10ps
module setup_hold_tb;
    reg clk20 = 1'b0;
    reg clk25 = 1'b0;
    reg clk40 = 1'b0;
    wire q1_20, p_20, pf_20, c4_20, q3_20, qf_20;
    wire q1_25, p_25, pf_25, c4_25, q3_25, qf_25;
    wire q1_40, p_40, pf_40, c4_40, q3_40, qf_40;
    integer errors;
    integer checked;

    two_paths t20 (.clk(clk20), .q1(q1_20), .p_end(p_20), .p_fix_end(pf_20), .clk4(c4_20), .q3(q3_20), .q_fix_end(qf_20));
    two_paths t25 (.clk(clk25), .q1(q1_25), .p_end(p_25), .p_fix_end(pf_25), .clk4(c4_25), .q3(q3_25), .q_fix_end(qf_25));
    two_paths t40 (.clk(clk40), .q1(q1_40), .p_end(p_40), .p_fix_end(pf_40), .clk4(c4_40), .q3(q3_40), .q_fix_end(qf_40));

    // The rising edge at 0 ns comes after every process has started, so the flip-flops see it.
    initial begin #0 clk20 = 1'b1; forever #1.0  clk20 = ~clk20; end
    initial begin #0 clk25 = 1'b1; forever #1.25 clk25 = ~clk25; end
    initial begin #0 clk40 = 1'b1; forever #2.0  clk40 = ~clk40; end

    // The time now in units of 10 ps, a whole number, so times compare exactly.
    function automatic integer now10;
        now10 = $rtoi($realtime * 100.0 + 0.5);
    endfunction

    // Check that a signal rose just now, at the time the lesson quotes (in units of 10 ps).
    task automatic rose(input [8*20-1:0] name, input integer want);
        $display("%0s rises at %0d ps", name, now10() * 10);
        checked = checked + 1;
        if (now10() != want) begin
            $display("FAIL: %0s at %0d ps, expected %0d ps", name, now10() * 10, want * 10);
            errors = errors + 1;
        end
    endtask

    // Each clock's second rising edge, one period after the first, then each signal's first rise.
    initial begin @(posedge clk20); @(posedge clk20); rose("T=2.0: next edge", 200); end
    initial begin @(posedge clk25); @(posedge clk25); rose("T=2.5: next edge", 250); end
    initial begin @(posedge clk40); @(posedge clk40); rose("T=4.0: next edge", 400); end
    initial begin @(posedge q1_20); rose("T=2.0: Q1", 30); end
    initial begin @(posedge p_20); rose("T=2.0: P end", 210); end
    initial begin @(posedge pf_20); rose("T=2.0: P fix end", 170); end
    initial begin @(posedge c4_20); rose("T=2.0: CLK4", 15); end
    initial begin @(posedge q3_20); rose("T=2.0: Q3, Q end", 10); end
    initial begin @(posedge qf_20); rose("T=2.0: Q fix end", 25); end
    initial begin @(posedge q1_25); rose("T=2.5: Q1", 30); end
    initial begin @(posedge p_25); rose("T=2.5: P end", 210); end
    initial begin @(posedge pf_25); rose("T=2.5: P fix end", 170); end
    initial begin @(posedge c4_25); rose("T=2.5: CLK4", 15); end
    initial begin @(posedge q3_25); rose("T=2.5: Q3, Q end", 10); end
    initial begin @(posedge qf_25); rose("T=2.5: Q fix end", 25); end
    initial begin @(posedge q1_40); rose("T=4.0: Q1", 30); end
    initial begin @(posedge p_40); rose("T=4.0: P end", 210); end
    initial begin @(posedge pf_40); rose("T=4.0: P fix end", 170); end
    initial begin @(posedge c4_40); rose("T=4.0: CLK4", 15); end
    initial begin @(posedge q3_40); rose("T=4.0: Q3, Q end", 10); end
    initial begin @(posedge qf_40); rose("T=4.0: Q fix end", 25); end

    initial begin
        errors = 0;
        checked = 0;
        $dumpfile("setup_hold.vcd");
        $dumpvars(0, setup_hold_tb);
        #5;
        if (checked != 21) begin
            $display("FAIL: %0d of 21 rises seen", checked);
            errors = errors + 1;
        end
        if (errors == 0)
            $display("PASS: every arrival time and clock edge is as the lesson quotes, at all three periods");
        $finish;
    end
endmodule
