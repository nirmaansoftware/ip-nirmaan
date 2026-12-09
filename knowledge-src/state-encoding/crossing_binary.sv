`timescale 1ns/1ns
module crossing_binary (
    input  logic clk,
    input  logic rst_n,
    input  logic req,
    input  logic tick,
    output logic go,
    output logic walk
);
    typedef enum logic [1:0] {GO = 2'b00, STOPPING = 2'b01, WALK = 2'b10, ENDING = 2'b11} state_t;
    state_t state, next;

    // 1. State register: flip-flops, loaded at each rising edge
    always_ff @(posedge clk or negedge rst_n)
        if (!rst_n) state <= GO;
        else        state <= next;

    // 2. Next-state logic: stay, unless an arrow is taken
    always_comb begin
        next = state;
        case (state)
            GO:       if (req)  next = STOPPING;
            STOPPING: if (tick) next = WALK;
            WALK:     if (tick) next = ENDING;
            ENDING:   if (tick) next = GO;
            default:            next = GO;
        endcase
    end

    // 3. Output logic: from the state alone
    assign go   = (state == GO);
    assign walk = (state == WALK);
endmodule
