module assertoff_tb;
  class Item;
    rand int len;
    constraint small_c { len < 16; }
  endclass
  initial begin
    Item c;
    c = new;
    c.len = 100;
    $assertoff;
    assert (c.randomize());
    $display("len is %0d", c.len);
    $finish;
  end
endmodule
