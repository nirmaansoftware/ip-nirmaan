// Self-checking bench for serial_rx.sv, 4 clocks per bit. clk rises at 10, 20, 30 ns
// and every 10 ns after; rst_n is low from 0 to 15 ns. Three runs on one line, each
// change 2 ns after a rising edge: a good frame (0xB2; rx falls at 92 ns, so clock 0
// is the edge at 100 ns), 0xB2 with a stop bit of 0 (clock 0 at 600 ns; rx stays low
// until 1012 ns), and a low pulse one clock long (1052 to 1062 ns). States as numbers:
// IDLE 0, START 1, DATA 2, STOP 3, WAIT_HIGH 4. PASS only when every check holds.
`timescale 1ns/1ns
module serial_rx_tb;
    logic clk, rst_n, rx, valid, frame_error;
    logic [7:0] data;
    integer errors, k;

    serial_rx #(.CLKS(4)) dut (.clk(clk), .rst_n(rst_n), .rx(rx), .data(data),
                               .valid(valid), .frame_error(frame_error));

    initial begin
        clk = 1'b0;
        #5;
        forever #5 clk = ~clk;
    end

    task automatic send(input logic [7:0] b, input logic stop);
        rx = 1'b0;                     // the start bit: 4 clocks of 10 ns
        #40;
        for (int i = 0; i < 8; i++) begin
            rx = b[i];                 // least significant bit first
            #40;
        end
        rx = stop;
    endtask

    initial begin
        rst_n = 1'b0; rx = 1'b1;
        #15 rst_n = 1'b1;
        #77  send(8'hB2, 1'b1);        // 92 ns
        #140 send(8'hB2, 1'b0);        // 592 ns
        #60  rx = 1'b1;                // 1012 ns
        #40  rx = 1'b0;                // 1052 ns
        #10  rx = 1'b1;                // 1062 ns
    end

    task automatic check(input logic ok, input string what);
        $display("%0t ns: rx=%b state=%0d cnt=%0d nbits=%0d data=%h valid=%b frame_error=%b",
                 $time, rx, dut.state, dut.cnt, dut.nbits, data, valid, frame_error);
        if (ok !== 1'b1) begin
            $display("FAIL at %0t ns: %s", $time, what);
            errors = errors + 1;
        end
    endtask

    // Every data sample must fall on clock 6 + 4k: 160 + 40k ns, then 660 + 40k ns
    initial begin
        k = 0;
        #1;
        forever begin
            @(posedge clk);
            if (dut.state == 3'd2 && dut.mid) begin
                $display("%0t ns: data bit sampled, rx=%b", $time, rx);
                if ($time != ((k < 8) ? 160 + 40 * k : 340 + 40 * k)) begin
                    $display("FAIL at %0t ns: sample time", $time);
                    errors = errors + 1;
                end
                k = k + 1;
            end
        end
    end

    initial begin
        errors = 0;
        $dumpfile("serial_rx.vcd");
        $dumpvars(0, serial_rx_tb);
        #101 check(dut.state == 3'd1, "START after clock 0");
        #20  check(dut.state == 3'd2, "DATA after the start check at clock 2");
        #100 check(data == 8'h80, "0x80 after bits 0 and 1");          // 221 ns
        #40  check(data == 8'h40, "0x40 after bit 2");                  // 261 ns
        #180 check(dut.state == 3'd3, "STOP after bit 7 at clock 34");  // 441 ns
        #34  check(!valid, "no valid before the stop sample");          // 475 ns
        #6   check(dut.state == 3'd0 && valid && data == 8'hB2, "valid, B2");  // 481 ns
        #10  check(!valid, "valid lasts one clock");                     // 491 ns
        #490 check(dut.state == 3'd4 && frame_error && !valid, "WAIT_HIGH, frame_error");  // 981 ns
        #10  check(!frame_error, "frame_error lasts one clock");         // 991 ns
        #20  check(dut.state == 3'd4, "WAIT_HIGH while rx is low");      // 1011 ns
        #10  check(dut.state == 3'd0, "IDLE once rx is high");           // 1021 ns
        #40  check(dut.state == 3'd1, "START after the low pulse");     // 1061 ns
        #10  check(dut.state == 3'd1, "START until the start check");   // 1071 ns
        #10  check(dut.state == 3'd0 && !valid && !frame_error, "false start: IDLE");  // 1081 ns
        #9   check(k == 16, "16 data samples");                          // 1090 ns
        if (errors == 0) $display("PASS: samples at clocks 6 + 4k, valid with b2, frame error, false start");
        $finish;
    end
endmodule
