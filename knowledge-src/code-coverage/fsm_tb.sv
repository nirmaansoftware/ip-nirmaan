module fsm_tb;
  typedef enum logic [1:0] {IDLE, BUSY, DONE} state_t;
  state_t     state;
  logic       clk, rst, start, abort;

  initial begin
    clk = 1'b0;
    rst = 1'b1;
    start = 1'b0;
    abort = 1'b0;
  end
  always #5 clk = ~clk;

  always_ff @(posedge clk)
    if (rst) state <= IDLE;
    else
      case (state)
        IDLE:    if (start) state <= BUSY;
        BUSY:    if (abort) state <= IDLE;
                 else       state <= DONE;
        DONE:    state <= IDLE;
        default: state <= IDLE;
      endcase

  initial begin
    @(negedge clk) rst = 1'b0;
    @(negedge clk) start = 1'b1;
    @(negedge clk) start = 1'b0;
    repeat (3) @(negedge clk);
    $display("final state %s", state.name());
    $finish;
  end
endmodule
