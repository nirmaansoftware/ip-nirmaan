module solve_tb;
  class Burst;
    rand bit [11:0] addr;
    rand bit [4:0]  beats;
    constraint beats_c { beats inside {[1:8]}; }
    constraint align_c { addr[1:0] == 0; }
    constraint page_c  { int'(addr) + int'(beats) * 4 <= 4096; }
  endclass

  class Order;
    rand bit [7:0] lo, med, hi;
    constraint wrong_c { lo < med < hi; }   // not what it looks like
  endclass

  initial begin
    Burst b;
    Order o;
    int bad;
    b = new;
    o = new;
    bad = 0;
    repeat (1000) begin
      if (b.randomize() == 0) $fatal(1, "randomize failed");
      if (b.addr[1:0] != 0 || int'(b.addr) + int'(b.beats) * 4 > 4096) bad++;
    end
    $display("bursts that broke a rule: %0d of 1000", bad);

    bad = 0;
    repeat (1000) begin
      if (o.randomize() == 0) $fatal(1, "randomize failed");
      if (!(o.lo < o.med && o.med < o.hi)) bad++;
    end
    $display("lo < med < hi was false in some draws: %s", bad > 0 ? "yes" : "no");
    $finish;
  end
endmodule
