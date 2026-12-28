// Run on Icarus, which keeps X and Z. A two-state run cannot show this.
module types_tb;
  logic [3:0] four;   // each bit is 0, 1, X or Z
  bit   [3:0] two;    // each bit is 0 or 1

  initial begin
    $display("before any write: logic=%b bit=%b", four, two);
    four = 4'bx01z;
    two  = four;
    $display("x01z copied to bit: %b", two);
    if (four == 4'b0010) $display("compare: equal");
    else                 $display("compare: not known to be equal");
    if ($isunknown(four)) $display("four holds an X or a Z");
    $finish;
  end
endmodule
