module seed_tb;
  initial begin
    $write("lengths:");
    repeat (6) $write(" %0d", $urandom_range(15));
    $write("\n");
    $finish;
  end
endmodule
