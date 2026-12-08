// A serial-in, parallel-out shift register: four rising-edge D flip-flops on
// one clock. At each edge stage 0 copies the serial input din, and every other
// stage copies the stage below it, so the word shifts left by one place. Every
// stage shows its copy 1 ns after the edge (a teaching model, not a real
// process). The register starts at 0000.
`timescale 1ns / 1ns
module shift_register (
    input  logic       clk,
    input  logic       din,
    output logic [3:0] q
);
    initial q = 4'b0000;

    always @(posedge clk) q <= #1 {q[2:0], din};
endmodule
