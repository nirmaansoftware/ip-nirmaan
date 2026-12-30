module proc_tb;
  mailbox #(int) box = new(2);   // holds at most two items

  task produce();
    for (int i = 1; i <= 4; i++) begin
      box.put(i);                // waits while the box is full
      $display("%0t put %0d", $time, i);
    end
  endtask

  task consume();
    int item;
    repeat (4) begin
      #10 box.get(item);         // waits while the box is empty
      $display("%0t got %0d", $time, item);
    end
  endtask

  initial begin
    fork
      #15 $display("%0t background job ran", $time);
    join_none                    // does not wait at all

    fork : isolation
      begin
        fork
          begin
            fork
              produce();
              consume();
            join                     // waits for both
            $display("%0t both done", $time);
          end
          #1000 $display("timeout");
        join_any                     // waits for the first of the two
        disable fork;                // kills only what was started in here
      end
    join
    $finish;
  end
endmodule
