module txn_tb;
  class Packet;
    int id;
    int len;

    function new(int new_id, int new_len);
      id  = new_id;
      len = new_len;
    endfunction

    function Packet copy();
      Packet c = new(id, len);
      return c;
    endfunction
  endclass

  initial begin
    Packet a, b, c;
    a = new(1, 4);
    b = a;          // a second handle to the same object
    c = a.copy();   // a second object with the same values
    a.len = 8;
    $display("a.len=%0d b.len=%0d c.len=%0d", a.len, b.len, c.len);
    $finish;
  end
endmodule
