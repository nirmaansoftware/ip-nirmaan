`timescale 1ns/1ns
module cb_tb;
    logic clk;
    logic d = 1'b0;
    logic q;

    dff u_dff (.clk(clk), .d(d), .q(q));

    initial clk = 1'b0;
    always #5 clk = ~clk;

    clocking cb @(posedge clk);
        default input #1step output #2;
        // Waiver: Verilator's lint misreads these clocking signals.
        /* verilator lint_off UNUSEDSIGNAL */
        /* verilator lint_off UNDRIVEN */
        output d;
        input q;
        /* verilator lint_on UNDRIVEN */
        /* verilator lint_on UNUSEDSIGNAL */
    endclocking

    initial begin
        @(cb) cb.d <= 1'b1;
        @(cb) cb.d <= 1'b0;
        @(cb) if (cb.q === 1'b1) $display("PASS: cb.q is 1 at 25 ns");
              else $display("FAIL: cb.q is %b at 25 ns", cb.q);
        $finish;
    end
endmodule
