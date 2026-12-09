`timescale 1ns/1ns
module x_demo (
  input  logic       r,
  output logic       and0,
  output logic       and1,
  output logic       or1,
  output logic [1:0] inc,
  output logic       y
);
  assign and0 = r & 1'b0;
  assign and1 = r & 1'b1;
  assign or1  = r | 1'b1;
  assign inc  = {1'b0, r} + 2'd1;
  always_comb begin
    if (r) y = 1'b1;
    else   y = 1'b0;
  end
endmodule
