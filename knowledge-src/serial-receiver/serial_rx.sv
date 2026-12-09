`timescale 1ns/1ns
module serial_rx #(
    parameter int CLKS = 4               // clocks per bit
) (
    input  logic       clk,
    input  logic       rst_n,
    input  logic       rx,               // the line: 1 while idle
    output logic [7:0] data,
    output logic       valid,
    output logic       frame_error
);
    typedef enum logic [2:0] {IDLE, START, DATA, STOP, WAIT_HIGH} state_t;
    state_t state, next;
    localparam int W = $clog2(CLKS);
    logic [W-1:0] cnt;                   // clocks to the next sample
    logic [2:0]   nbits;                 // data bits taken in
    logic mid, last, done, bad_stop;

    assign mid  = (cnt == 0);            // a sample point
    assign last = (nbits == 3'd7);

    // State register
    always_ff @(posedge clk or negedge rst_n)
        if (!rst_n) state <= IDLE;
        else        state <= next;

    // Next state, and the arrows' outputs
    always_comb begin
        next     = state;
        done     = 1'b0;
        bad_stop = 1'b0;
        case (state)
            IDLE:      if (!rx) next = START;
            START:     if (mid) begin
                           if (rx) next = IDLE;           // a false start
                           else    next = DATA;
                       end
            DATA:      if (mid && last) next = STOP;
            STOP:      if (mid) begin
                           if (rx) begin
                               next = IDLE;      done = 1'b1;
                           end else begin
                               next = WAIT_HIGH; bad_stop = 1'b1;
                           end
                       end
            WAIT_HIGH: if (rx) next = IDLE;
            default:   next = IDLE;
        endcase
    end

    // The helpers: counters, shift register, output registers
    always_ff @(posedge clk or negedge rst_n)
        if (!rst_n) begin
            cnt   <= W'(CLKS / 2 - 1);
            nbits <= '0;
            data  <= '0;
            valid <= 1'b0;
            frame_error <= 1'b0;
        end else begin
            if (state == IDLE) cnt <= W'(CLKS / 2 - 1);  // half a bit
            else if (mid)      cnt <= W'(CLKS - 1);      // a whole bit
            else               cnt <= cnt - 1'b1;
            if (state != DATA) nbits <= '0;
            else if (mid)      nbits <= nbits + 1'b1;
            if (state == DATA && mid) data <= {rx, data[7:1]};
            valid       <= done;
            frame_error <= bad_stop;
        end
endmodule
