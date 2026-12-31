// Stand-in for the APB decoder, for simulation of generated wrappers only: region select and answer
// multiplexing, an error beyond the last region, no timeout. Not a design to build from.
module apb_decoder #(
    parameter integer N = 4, parameter integer ADDR_BITS = 16, parameter integer REGION_BITS = 12, parameter integer TIMEOUT = 16
) (
    input wire pclk, input wire presetn, input wire psel, input wire penable, input wire [ADDR_BITS-1:0] paddr,
    output reg pready, output reg [31:0] prdata, output reg pslverr,
    output reg [N-1:0] t_psel, input wire [N-1:0] t_pready, input wire [N*32-1:0] t_prdata, input wire [N-1:0] t_pslverr
);
    integer i;
    always @* begin
        t_psel = 0; pready = 1; prdata = 0; pslverr = psel;
        for (i = 0; i < N; i = i + 1)
            if (psel && (paddr >> REGION_BITS) == i) begin
                t_psel[i] = 1; pready = t_pready[i]; prdata = t_prdata[i*32 +: 32]; pslverr = t_pslverr[i];
            end
    end
endmodule
