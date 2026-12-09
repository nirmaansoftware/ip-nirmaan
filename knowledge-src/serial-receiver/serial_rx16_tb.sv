// Self-checking bench for serial_rx.sv, 16 clocks per bit: one good frame, 0xB2.
// clk rises every 10 ns from 10 ns; rx falls at 92 ns, so clock 0 is the edge at
// 100 ns and clock n is at 100 + 10n ns. No waveform is kept.
`timescale 1ns/1ns
module serial_rx16_tb;
    logic clk, rst_n, rx, valid, frame_error;
    logic [7:0] data;
    integer errors, k;
    localparam logic [7:0] SENT = 8'hB2;

    serial_rx #(.CLKS(16)) dut (.clk(clk), .rst_n(rst_n), .rx(rx), .data(data),
                                .valid(valid), .frame_error(frame_error));

    initial begin
        clk = 1'b0;
        #5;
        forever #5 clk = ~clk;
    end

    initial begin
        rst_n = 1'b0; rx = 1'b1;
        #15 rst_n = 1'b1;
        #77 rx = 1'b0;                 // 92 ns: the start bit, 16 clocks
        #160;
        for (int i = 0; i < 8; i++) begin
            rx = SENT[i];              // least significant bit first
            #160;
        end
        rx = 1'b1;                     // the stop bit
    end

    task automatic check(input logic ok, input string what);
        $display("clock %0t: %s", ($time - 100) / 10, what);
        if (ok !== 1'b1) begin
            $display("FAIL at %0t ns: %s", $time, what);
            errors = errors + 1;
        end
    endtask

    initial begin
        errors = 0;
        k = 0;
        forever begin
            @(posedge clk);
            if (dut.state == 3'd1 && dut.mid) check($time == 100 + 10 * 8, "start bit checked");
            if (dut.state == 3'd2 && dut.mid) begin
                check($time == 100 + 10 * (24 + 16 * k), "data bit sampled");
                k = k + 1;
            end
            if (dut.state == 3'd3 && dut.mid) check($time == 100 + 10 * 152, "stop bit checked");
            if (valid) begin
                check(k == 8 && data == SENT && !frame_error, "valid, b2");
                if (errors == 0) $display("PASS: start at clock 8, bit k at 24 + 16k, stop at 152");
                $finish;
            end
        end
    end
endmodule
