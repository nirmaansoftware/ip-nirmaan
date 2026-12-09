// Wrong on purpose: lint reports LATCH and CASEINCOMPLETE.
`timescale 1ns/1ns
module unit_latch (
    input  logic [1:0] op,
    input  logic       a,
    input  logic       b,
    output logic       y
);
    always_comb begin
        case (op)
            2'b00: y = a & b;
            2'b01: y = a | b;
            2'b10: y = a ^ b;
        endcase
    end
endmodule
