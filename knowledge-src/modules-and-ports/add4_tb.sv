`timescale 1ns/1ns
// Drives add4 and add4_typo with the same inputs, prints both with their
// inner carries, and checks add4 against a + b + cin for all 512 input rows.
module add4_tb;
    logic [3:0] a, b, sum, sum_typo;
    logic       cin, cout, cout_typo;
    int         errors;

    add4      u_add4 (.a(a), .b(b), .cin(cin), .sum(sum),      .cout(cout));
    add4_typo u_typo (.a(a), .b(b), .cin(cin), .sum(sum_typo), .cout(cout_typo));

    task automatic show(input logic [3:0] want, input logic [3:0] want_typo);
        $display("a=%b b=%b cin=%b: add4 c1 c2 c3=%b %b %b sum=%b cout=%b; add4_typo c3=%b sum=%b cout=%b",
                 a, b, cin, u_add4.c1, u_add4.c2, u_add4.c3, sum, cout,
                 u_typo.c3, sum_typo, cout_typo);
        if (sum !== want || cout !== 1'b0 || sum_typo !== want_typo || cout_typo !== 1'b0)
            errors++;
    endtask

    initial begin
        errors = 0;
        cin = 1'b0;
        a = 4'b0110; b = 4'b0111; #1 show(4'b1101, 4'b1x01);
        a = 4'b0011; b = 4'b0101; #1 show(4'b1000, 4'bxx00);
        for (int i = 0; i < 512; i++) begin
            {cin, a, b} = 9'(i);
            #1;
            if ({cout, sum} !== 5'(a) + 5'(b) + 5'(cin)) errors++;
        end
        if (errors == 0)
            $display("PASS: add4 1101 and 1000, add4_typo 1x01 and xx00, carry out 0; add4 equals a + b + cin in all 512 rows");
        else
            $display("FAIL: %0d errors", errors);
        $finish;
    end
endmodule
