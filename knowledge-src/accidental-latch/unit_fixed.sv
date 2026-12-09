`timescale 1ns/1ns
module unit_fixed (
    input  logic [1:0] op,
    input  logic       a,
    input  logic       b,
    output logic       y
);
    always_comb begin
        y = 1'b0;
        case (op)
            2'b00:   y = a & b;
            2'b01:   y = a | b;
            2'b10:   y = a ^ b;
            default: ;
        endcase
    end
endmodule
