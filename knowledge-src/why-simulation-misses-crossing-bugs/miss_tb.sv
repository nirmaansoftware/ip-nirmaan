module miss_tb;
  logic       src, dst;
  logic [3:0] count, wire_in, seen, prev, late;
  int         errors, samples;
  bit         model_delay;

  initial begin
    model_delay = $test$plusargs("DELAY") != 0;
    src = 1'b0; dst = 1'b0;
    count = '0; wire_in = '0; seen = '0; prev = '0; late = '0;
    errors = 0; samples = 0;
  end
  always #7 src = ~src;
  always #5 dst = ~dst;

  always @(posedge src) count <= count + 4'd1;   // binary, on purpose

  // one receiving flip-flop only, to keep the example short; real designs use two
  // for 4 time units after a change, the model holds some changed bits back
  always @(count) begin
    late = model_delay ? (4'($urandom) & (count ^ prev)) : 4'd0;
    wire_in = (count & ~late) | (prev & late);
    prev = count;
    #4 wire_in = count;
  end

  logic [3:0] last;
  initial last = '0;
  always @(posedge dst) begin
    seen <= wire_in;
    last <= seen;
    samples <= samples + 1;
    // a counter may only stay or move forward a little
    if (4'(seen - last) > 4'd2) errors <= errors + 1;
  end

  initial begin
    #2000;
    $display("%0d samples, %0d impossible jumps", samples, errors);
    $finish;
  end
endmodule
