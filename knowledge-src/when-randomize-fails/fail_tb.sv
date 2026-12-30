module fail_tb;
  class Cmd;
    rand bit [7:0] len;
    constraint small_c { len < 16; }
  endclass

  initial begin
    Cmd c;
    int ok;
    c = new;
    c.len = 7;
    ok = c.randomize() with { len > 20; };   // cannot both be true
    $display("randomize returned %0d, len is still %0d", ok, c.len);

    c.small_c.constraint_mode(0);            // switch one rule off
    ok = c.randomize() with { len > 20; };
    $display("with small_c off it returned %0d, len above 20: %s",
             ok, c.len > 20 ? "yes" : "no");
    $finish;
  end
endmodule
