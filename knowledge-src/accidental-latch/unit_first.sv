// Not on the page: unit_fixed with only its first fix, the default
// assignment y = 1'b0, and no default item. Lint reports CASEINCOMPLETE
// and no LATCH; Check yourself question 4 rests on this.
`timescale 1ns/1ns
module unit_first (
    input  logic [1:0] op,
    input  logic       a,
    input  logic       b,
    output logic       y
);
    always_comb begin
        y = 1'b0;
        case (op)
            2'b00: y = a & b;
            2'b01: y = a | b;
            2'b10: y = a ^ b;
        endcase
    end
endmodule
