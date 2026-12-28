module m;
  mailbox #(int) box = new(2);
  initial begin
    int v;
    fork
      begin box.get(v); $display("%0t got %0d", $time, v); end
      begin #20 box.put(7); $display("%0t put", $time); end
    join
    $finish;
  end
endmodule
