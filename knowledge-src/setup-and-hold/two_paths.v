// Two paths between flip-flops on one clock, for /knowledge/setup-and-hold/.
// The delays are a teaching model, not a real process.
//   Path P: flip-flop FF1 (clock-to-q 0.3 ns, its longest), then 1.8 ns of logic to
//           the input of FF2 (p_end); after the second fix, 1.4 ns of logic (p_fix_end).
//   Path Q: flip-flop FF3 (clock-to-q 0.10 ns, its shortest), wired straight to the
//           input of FF4 (q3); after the fix, through 0.15 ns of buffers (q_fix_end).
//           FF4's clock (clk4) reaches it 0.15 ns after clk: the clock skew.
// Only arrival times are modelled, each delay as a fixed delay. The capturing
// flip-flops FF2 and FF4, and their setup and hold times, are not: the lesson
// computes the checks from the stored numbers. Every signal starts at 0, the old data.
`timescale 1ns / 10ps
module two_paths (
    input  wire clk,
    output reg  q1,         // FF1's output, where path P's new data leaves
    output reg  p_end,      // FF2's input, after 1.8 ns of logic
    output reg  p_fix_end,  // FF2's input, after 1.4 ns of logic (the second fix)
    output reg  clk4,       // FF4's clock, 0.15 ns late
    output reg  q3,         // FF3's output, wired straight to FF4's input
    output reg  q_fix_end   // FF4's input, after 0.15 ns of buffers (the fix)
);
    initial begin
        q1 = 1'b0;
        p_end = 1'b0;
        p_fix_end = 1'b0;
        clk4 = 1'b0;
        q3 = 1'b0;
        q_fix_end = 1'b0;
    end
    // New data (a 1) leaves both launching flip-flops at a rising edge.
    always @(posedge clk) q1 <= #0.3 1'b1;
    always @(posedge clk) q3 <= #0.1 1'b1;
    // Each later signal follows the one before it after a fixed delay.
    always @(q1)  p_end     <= #1.8  q1;
    always @(q1)  p_fix_end <= #1.4  q1;
    always @(clk) clk4      <= #0.15 clk;
    always @(q3)  q_fix_end <= #0.15 q3;
endmodule
