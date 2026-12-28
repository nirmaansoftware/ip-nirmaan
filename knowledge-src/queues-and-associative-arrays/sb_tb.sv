module sb_tb;
  int expected[int];     // associative array: id to expected data
  int order[$];          // queue: ids in the order they were sent
  int checks, errors;

  function void request(int id, int data);
    expected[id] = data;
    order.push_back(id);
  endfunction

  function void response(int id, int data);
    checks++;
    if (!expected.exists(id)) begin
      errors++;
      $display("id %0d: nothing was waiting", id);
    end else begin
      if (expected[id] != data) begin
        errors++;
        $display("id %0d: expected %0d, got %0d", id, expected[id], data);
      end
      expected.delete(id);
    end
  endfunction

  initial begin
    request(3, 30);
    request(7, 70);
    request(9, 90);
    response(7, 70);     // out of order is allowed here
    response(3, 31);     // wrong data
    response(3, 30);     // same id again
    $display("sent first: id %0d", order.pop_front());
    $display("checks=%0d errors=%0d still waiting=%0d", checks, errors, expected.num());
    $finish;
  end
endmodule
