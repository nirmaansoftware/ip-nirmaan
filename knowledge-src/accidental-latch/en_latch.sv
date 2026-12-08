// Wrong on purpose: lint reports LATCH.
`timescale 1ns/1ns
module en_latch (
    input  logic en,
    input  logic d,
    output logic q
);
    always_comb begin
        if (en) q = d;
    end
endmodule
