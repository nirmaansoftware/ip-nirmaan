module dist_tb;
  class Cmd;
    rand bit [3:0] len;
    rand bit       is_write;
    constraint len_c  { len dist {0 := 40, [1:14] :/ 20, 15 := 40}; }
    constraint kind_c { soft is_write == 0; }
  endclass

  initial begin
    Cmd c;
    int zero, mid, top, writes;
    c = new;
    repeat (1000) begin
      if (c.randomize() == 0) $fatal(1, "randomize failed");
      if (c.len == 0) zero++; else if (c.len == 15) top++; else mid++;
      if (c.is_write) writes++;
    end
    $display("len 0 and 15 each near 400: %s",
             (zero > 320 && zero < 480 && top > 320 && top < 480) ? "yes" : "no");
    $display("writes with the soft rule alone: %0d", writes);

    if (c.randomize() with { is_write == 1; len < 4; } == 0) $fatal(1, "randomize failed");
    $display("inline: is_write=%0d len below 4: %s", c.is_write, c.len < 4 ? "yes" : "no");
    $finish;
  end
endmodule
