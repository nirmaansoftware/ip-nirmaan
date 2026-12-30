module why_tb;
  bit seen[16][2];   // [length][is_write]

  function automatic int count();
    int n = 0;
    foreach (seen[l, w]) if (seen[l][w]) n++;
    return n;
  endfunction

  initial begin
    // directed: the cases someone thought of
    seen[0][0] = 1; seen[0][1] = 1; seen[15][0] = 1; seen[15][1] = 1;
    $display("directed: %0d of 32 combinations", count());

    for (int i = 1; i <= 200; i++) begin
      seen[$urandom_range(15)][$urandom_range(1)] = 1;
      if (i == 20 || i == 200)
        $display("plus %0d random: %0d of 32", i, count());
    end
    $finish;
  end
endmodule
