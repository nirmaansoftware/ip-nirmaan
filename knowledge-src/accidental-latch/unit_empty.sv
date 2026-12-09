// Not on the page: unit_fixed with only its empty default item and no
// default assignment first. The empty item assigns nothing, so op = 11
// still leaves y unassigned: in the run y_empty holds, as y_latch does.
`timescale 1ns/1ns
module unit_empty (
    input  logic [1:0] op,
    input  logic       a,
    input  logic       b,
    output logic       y
);
    always_comb begin
        case (op)
            2'b00:   y = a & b;
            2'b01:   y = a | b;
            2'b10:   y = a ^ b;
            default: ;
        endcase
    end
endmodule
