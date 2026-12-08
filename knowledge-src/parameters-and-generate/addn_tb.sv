`timescale 1ns/1ns
module addn_tb;
    for (genvar k = 1; k <= 4; k++) begin : gen_n
        localparam int N = 2 * k;
        logic [N-1:0] a;
        logic [N-1:0] b;
        logic [N-1:0] sum;
        logic         cout;
        int           errors = 0;

        addn #(.N(N)) dut (.a(a), .b(b), .sum(sum), .cout(cout));

        initial begin
            for (int i = 0; i < 2 ** N; i++) begin
                for (int j = 0; j < 2 ** N; j++) begin
                    a = i[N-1:0];
                    b = j[N-1:0];
                    #1;
                    if ({cout, sum} != (N + 1)'(i + j)) errors++;
                end
            end
            if (errors == 0) $display("PASS: N = %0d, all %0d sums right", N, 4 ** N);
            else             $display("FAIL: N = %0d, %0d sums wrong", N, errors);
            if (N == 6) begin
                a = N'(45);
                b = N'(30);
                #1 $display("N = 6: a = %b, b = %b, sum = %b (%0d), cout = %b", a, b, sum, sum, cout);
            end
        end
    end
endmodule
