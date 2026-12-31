Gemini refused the RTL of a bridge twice because the end of its testbench was
missing. The engine had sent all of it. `agy` 1.6.6 cuts any message after about
191,600 bytes, puts a marker there and goes on without an error, while the runtime
claimed room for 800,000 characters.

A prompt over 150,000 bytes (`AGY_MESSAGE`) now goes to `agy` as several messages of
one conversation, over its stream input; the answer to the last one counts. A part
without its own answer makes the call a recorded failure, so a prompt that did not
arrive whole can no longer be judged. Measured with 260,000 characters of numbered
lines: cut as one message, complete as two. Shorter prompts are sent as before.
