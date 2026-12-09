`timescale 1ns/1ns
module clog2_tb;
    int k;
    int errors = 0;

    initial begin
        for (int r = 0; r < 16; r++) begin
            $write("N %0d to %0d:", 16 * r, 16 * r + 15);
            for (int n = 16 * r; n < 16 * r + 16; n++) $write(" %0d", $clog2(n));
            $write("\n");
        end
        $display("N 256: %0d", $clog2(256));
        for (int n = 0; n <= 256; n++) begin
            k = 0;
            while ((1 << k) < n) k++;
            if ($clog2(n) != k) errors++;
        end
        if (errors == 0) $display("PASS: $clog2(N) is the smallest k with 2**k >= N, N = 0 to 256");
        else             $display("FAIL: %0d values differ", errors);
    end
endmodule
