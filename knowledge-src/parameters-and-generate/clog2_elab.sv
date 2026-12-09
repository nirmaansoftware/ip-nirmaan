`timescale 1ns/1ns
module clog2_elab;
    for (genvar r = 0; r < 16; r++) begin : gen_row
        localparam int B = 16 * r;
        $info("N %0d to %0d: %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
              B, B + 15,
              $clog2(B),      $clog2(B + 1),  $clog2(B + 2),  $clog2(B + 3),
              $clog2(B + 4),  $clog2(B + 5),  $clog2(B + 6),  $clog2(B + 7),
              $clog2(B + 8),  $clog2(B + 9),  $clog2(B + 10), $clog2(B + 11),
              $clog2(B + 12), $clog2(B + 13), $clog2(B + 14), $clog2(B + 15));
    end
    $info("N 256: %0d", $clog2(256));
endmodule
