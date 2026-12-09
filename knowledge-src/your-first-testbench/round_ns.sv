`timescale 1ns/1ns
// Not shown on the page: the rounding behind Check yourself question 1 (#1.4) and the
// course check (#1.6). Each delay is rounded to the 1 ns precision before it is waited.
module round_ns;
    initial begin
        #1.4 $display("after #1.4: %0t ns", $time);
        #1.6 $display("after #1.6 more: %0t ns", $time);
        if ($time == 3) $display("PASS: the two delays ended at 1 ns and 3 ns");
        else            $display("FAIL: the two delays ended at %0t ns", $time);
        $finish;
    end
endmodule
