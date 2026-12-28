module clamp_tb;
  // the block should add two bytes and stop at 255
  function automatic logic [7:0] sat_add(input logic [7:0] a, input logic [7:0] b);
    logic [8:0] sum;
    sum = {1'b0, a} + {1'b0, b};
    return (sum > 9'd256) ? 8'd255 : sum[7:0];  // planted bug: should be > 255
  endfunction

  initial begin
    logic [7:0] a, b, got;
    int want, i;
    for (i = 0; i < 200; i++) begin
      a = 8'($urandom);
      b = 8'($urandom);
      got = sat_add(a, b);
      want = (int'(a) + int'(b) > 255) ? 255 : int'(a) + int'(b);
      if (int'(got) != want) begin
        $display("FAIL draw %0d: %0d + %0d gave %0d, want %0d", i, a, b, got, want);
        $finish;
      end
    end
    $display("PASS");
    $finish;
  end
endmodule
