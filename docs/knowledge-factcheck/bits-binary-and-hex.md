# Fact check: Bits, binary and hex (/knowledge/bits-binary-and-hex/)

Date: 2026-12-07. Written by the builder (agent).

Misconception: "Hex is a different kind of number, stored differently inside the chip." Fix: hex is only a way of writing bits; each hex digit is exactly four bits, and the chip holds the same bits either way (blueprint dl-01).
Figures and code: original. Drawn from the concept; nothing traced or copied. The register, its table of every 8-bit pattern and the 4-bit table are drawn by `scripts/knowledge_draw.py` from `knowledge-src/bits-binary-and-hex/run.toml` and pasted byte for byte; no Verilog on the page (blueprint decision 3).

## Sources

- S1: Lessons in Electric Circuits, Volume IV (Digital), chapter 1 "Numeration Systems", Tony R. Kuphaldt, undated (copyright 2000-2023), https://www.ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_1.html. Access: free, no login, read on 2026-12-07 (opened with WebFetch; the same URL fetched with curl and its text read in full locally to check each quote word for word). Licence: CC BY ("under the terms and conditions of the CC BY License", page footer); used as: cited.
- S2: 6.004 Computation Structures, Spring 2017, 1.1 Annotated Slides "Basics of Information", MIT OpenCourseWare, https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/pages/c1/c1s1/. Access: free, no login, read on 2026-12-07 (WebFetch; text checked locally as for S1). Licence: CC BY-NC-SA 4.0 (the footer's Creative Commons link goes to creativecommons.org/licenses/by-nc-sa/4.0/); used as: cited.
- S3: Lessons in Electric Circuits, Volume IV (Digital), chapter 2 "Binary Arithmetic", section "Bit groupings", Tony R. Kuphaldt, undated (copyright 2000-2023), https://www.ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_2.html. Access: free, no login, read on 2026-12-07 (WebFetch; text checked locally). Licence: CC BY (page footer); used as: cited. Used for byte, nibble, word and the "decide how many bits" sentence: neither S1 nor S2 defines a byte.

S1 and S2 are independent (different authors and publishers); the page follows neither's order, examples or problems. The worked example (1011 0110), the decimal example 4037, the Try it values and every quiz question are our own; every number is recomputed by the script in Runs. No Wikipedia, no dated facts, no products. Quotes keep the sources' words; curly apostrophes and quotes are written straight, S1's "2 4 = 16" and S2's typeset powers are written as 2^4 and 2^N.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | In one line: a bit is one tiny switch, 0 or 1; eight in a row count from 0 to 255; hex writes the same switches four at a time | S1 | "representing each bit of the numbers by a circuit which is either on (current) or off (no current)"; "8 bits in a binary numeration system can represent 256 different integer number values, from 0 to 11111111 (binary), or 0 to 255 (decimal)"; "with hexadecimal, the binary bits are grouped in four's (because 2^4 = 16)" | holds; "switch" is the everyday analogy (C5) for S1's on or off circuit |
| 2 | A bit is one binary digit: either 0 or 1, never anything in between | S1, S2, S3 | S1: "we refer to each cipher position in binary as a bit rather than the familiar word digit used in the decimal system." S2: "a bit is a quantity that can take on the value 0 or 1." S3: "Bit : A single, bivalent unit of binary notation." | holds |
| 3 | Writing numbers with only those two symbols is binary, or base two | S1 | "The two allowable cipher symbols for the binary system of numeration are "1" and "0,"" and "Binary is referred to as "base two" numeration" | holds |
| 4 | Chips use binary because two states are simple to make: each bit is held by a circuit that is either on or off | S1 | "the primary reason that the binary numeration system is used in modern electronic computers is because of the ease of representing two cipher states (0 and 1) electronically. With relatively simple circuitry, we can perform mathematical operations on binary numbers by representing each bit of the numbers by a circuit which is either on (current) or off (no current)." | holds |
| 5 | More bits need more circuits, so a designer decides first how many bits a number gets | S3 | "in designing a digital circuit, we must first decide how many bits (maximum) we would like to be able to represent, since each bit requires one on/off circuit to represent it." | holds |
| 6 | In this course, a row of bits kept together is called a register | S3 | "it is common to design the system for a common "bit width:" a maximum number of bits allocated to represent numerical quantities." The word "register" is this course's name for the picture, stated as such on the page; no source claim is made | holds |
| 7 | In decimal, 4037 is 4 thousands, 0 hundreds, 3 tens and 7 ones: each place is worth ten times the place to its right, its place value or weight | S1 | "Each cipher is called a digit in the decimal numeration system, and each weight, or place value , is ten times that of the one to the immediate right." 4037 is our own number (S1 uses another); recomputed in Runs | holds |
| 8 | Binary weights double: from the right 1, 2, 4, ... 128 for eight bits | S1 | "we only have two cipher symbols, and each weight constant is twice as much as the one before it." "The rightmost place is the ones place, just as with decimal notation. Proceeding to the left, we have the twos place, the fours place, the eights place, the sixteens place, and so on." | holds |
| 9 | A bit of 1 adds its weight to the total; a bit of 0 adds nothing; 1101 = 8 + 4 + 1 = 13; counting goes 0, 1, 10, 11, 100, 101 | S1 | "a bit value of "1" means that the respective place weight gets added to the total value, and a bit value of "0" means that the respective place weight does not get added to the total value." Counting table: "Two 2 10", "Three 3 11", "Four 4 100", "Five 5 101", "Thirteen 13 1101" | holds |
| 10 | The rightmost bit, weight 1, is the least significant bit (LSB) | S1 | "The bit on the far right side is called the Least Significant Bit (LSB), because it stands in the place of the lowest weight (the one's place)." | holds |
| 11 | The leftmost bit, with the highest weight (128 in eight bits), is the most significant bit (MSB) | S1 | "The bit on the far left side is called the Most Significant Bit (MSB), because it stands in the place of the highest weight (the one hundred twenty-eight's place)." | holds |
| 12 | The register numbers its bits from the LSB: bit 0 has weight 1, bit 7 weight 128, so bit k weighs 2^k | S2 | "group the binary digits into sets of 4, starting with the least-significant bit (that's the bit with weight 2^0)"; "multiply each binary digit by its corresponding weight in the base-2 representation"; the bit labels are the drawing's (register.svg: "bit 7" over 128 to "bit 0" over 1) | holds |
| 13 | n bits make 2^n patterns; each extra bit doubles the count; two bits make 4, three 8, eight 256 | S1 | "the answer is found by taking base of the numeration system (10 for decimal, 2 for binary) and raising it to the power of the number of places." "With each additional place position to the number field, the capacity for representing numbers increases by a factor of the base (10 for decimal, 2 for binary)." The "ends in 0 or in 1" reason is our wording of the same doubling | holds |
| 14 | Read as a plain count, the smallest value is 0 (every bit 0) and the largest 2^n - 1 (every bit 1); eight bits count from 0 to 255 | S2, S1 | S2: "With this N-bit representation, the smallest number that can be represented is 0 (when all the binary digits are 0) and the largest number is 2^N - 1 (when all the binary digits are 1)." S1, row 1 | holds |
| 15 | Hexadecimal, or hex, is base sixteen, with digits 0 to 9, then A to F for ten to fifteen | S1, S2 | S1: "Another system is called hexadecimal , because it is a place-weighted system with a base of sixteen. Valid ciphers include the normal decimal symbols 0, 1, 2, 3, 4, 5, 6, 7, 8, and 9, plus six alphabetical characters A, B, C, D, E, and F, to make a total of sixteen." Counting table: "Ten 10 1010 12 A" to "Fifteen 15 1111 17 F". S2: "radix-16 representation, called hexadecimal or "hex" for short" | holds |
| 16 | Four bits make 2^4 = 16 patterns, so each hex digit stands for exactly one group of four bits | S2, S1 | S2: "Since there are 16 possible combinations of 4 binary bits, we'll need 16 hexadecimal digits". S1: "with hexadecimal, the binary bits are grouped in four's (because 2^4 = 16)" | holds |
| 17 | Binary to hex: group the bits in fours from the LSB, add zeros on the left to fill the last group, write each group's digit | S2, S1 | S2: "To convert a binary number to hex, group the binary digits into sets of 4, starting with the least-significant bit". S1: "adding (implied) zeros as necessary to make complete 4-bit groups" | holds |
| 18 | Hex to binary: write each hex digit as its four bits | S1 | "the conversion from either octal or hexadecimal to binary is done by taking each octal or hexadecimal digit and converting it to its equivalent binary (3 or 4 bit) group, then putting all the binary bit groups together." | holds |
| 19 | Each group converts on its own, which is why hex and binary convert so directly | S1 | "binary bits can be grouped together and directly converted to or from their respective octal or hexadecimal digits." | holds; reworded in the draft from "nothing is calculated across groups, which is why hex is quick to read", a claim about reading speed no source makes |
| 20 | Hex is not a different kind of number and is not stored differently: the chip holds bits; hex is a shorter way for people to write them; 1011 0110, 0xB6 and 182 are one pattern written three ways (the misconception) | S1, S2 | S1: "Their primary purpose in being is to serve as a "shorthand" method of denoting a number represented electronically in binary form." S1: "we have to distinguish the difference between numbers and the symbols we use to represent numbers." S2: "each group of 4 binary digits is represented using a single hex digit." The three forms recomputed in Runs | holds |
| 21 | Long rows of 1s and 0s are tedious to copy and prone to mistakes | S2 | "Long strings of binary digits are tedious and error-prone to transcribe, so let's find a more convenient notation" | holds |
| 22 | Eight bits grouped as one value make a byte, so a byte is two hex digits, 0x00 to 0xFF | S3 | "Eight bits, grouped together to form a single binary quantity, is known as a byte ." Two digits and the range follow from row 16; recomputed in Runs | holds |
| 23 | Four bits are sometimes called a nibble | S3 | "Four bits, grouped together as one binary number, is known by the humorous title of nibble , often spelled as nybble ." | holds |
| 24 | A written number does not say its base: 10 could be ten, two or sixteen | S1 | "To avoid unnecessary confusion, we have to denote which form of numeration we're using when we write (or type!)." Counting tables: "Two 2 10" (binary) and "Sixteen 16 10000 20 10" (hex) | holds |
| 25 | Hex gets 0x in front, as in 0xB6 | S2 | "To prevent any confusion, we'll use a special prefix "0x" to indicate when a number is being shown in hex" | holds |
| 26 | In this course a bit pattern is written in groups of four and called bits; any other plain number is decimal | S1, S2 | S1: "As usual, if no subscript is shown, the cipher(s) are assumed to be representing a decimal number." S2 writes "0111 1101 0000" in groups of four. The grouping is this course's convention, stated as such | holds |
| 27 | Go deeper: octal, base eight, groups bits in threes (2^3 = 8); 1011 0110 is 010 110 110, octal 266 | S1 | "One of those numeration systems is called octal , because it is a place-weighted system with a base of eight." "With octal, the binary bits are grouped in three's (because 2^3 = 8)". 266 recomputed in Runs | holds |
| 28 | Go deeper: hex is the more common shorthand because bit groups in digital equipment are commonly multiples of eight (8, 16, 32, 64), which split into fours but not threes | S1 | "Incidentally, hexadecimal notation is more popular, because binary bit groupings in digital equipment are commonly multiples of eight (8, 16, 32, 64, and 128 bit), which are also multiples of 4. Octal, being based on binary bit groups of 3, doesn't work out evenly with those common bit group sizings." | holds |
| 29 | Go deeper: a word is the standard width of one system, for example 16, 32 or 64 bits, so its size depends on the system; a 32-bit word is eight hex digits | S3, S2 | S3: "The most ambiguous term by far is word , referring to the standard bit-grouping within a particular digital system. For a computer system using a 32 bit-wide "data path," a "word" would mean 32 bits. If the system used 16 bits as the standard grouping for binary quantities, a "word" would mean 16 bits." S2: "choosing a 32-bit or a 64-bit representation". Eight digits recomputed in Runs | holds |
| 30 | Picture steps and worked example: 1011 0110 = 128 + 32 + 16 + 4 + 2 = 182; 1011 = 11 = B, 0110 = 6, so 0xB6; check 11 x 16 + 6 = 182; back again, 0xB6 is 1011 0110 | S1, S2 | Method: rows 9, 17 and 18; the hex place weight: S1 "each place weight differs from the one before it by a factor of sixteen". The numbers are our own and recomputed in Runs; register.svg reads "unsigned 182, signed -74, hex 0xB6" | holds |
| 31 | Picture caption: unsigned is a plain count from 0, every weight positive; signed is how the same bits can hold negative numbers (the next lesson) | S2 | "a representation for unsigned integers, numbers starting at 0 and counting up from there"; "most modern digital systems use the two's complement binary representation for signed integers. In this representation, the high-order bit of an N-bit two's complement number has a negative weight" | holds; the drawing's signed reading (-74) is not taught here, only named (see the builder's notes) |
| 32 | Try it: 100 = 64 + 32 + 4, so bits 6, 5 and 2 are 1: 0110 0100, hex 0x64; 0xFF is 1111 1111, 255, the largest 8-bit value (2^8 - 1); its signed reading is -1 | S1, S2 | Rows 9, 14 and 17; the values are our own and recomputed in Runs; the register-states.html row 11111111 reads "255", "-1", "0xFF" | holds |
| 33 | Check yourself Q1: what is 0010 1101 in decimal: 45 (32 + 8 + 4 + 1) (O1) | S1 | Rows 8 and 9; recomputed in Runs. Option b (180) is the pattern read from the wrong end, 1011 0100 (recomputed); option c, 0x2D, is the same pattern in hex (recomputed) | holds |
| 34 | Check yourself Q2: write 0x9C in binary: 1001 1100 (O2) | S1 | Row 18 and the counting table: "Nine 9 1001 11 9", "Twelve 12 1100 14 C"; option b's 1011 is "Eleven 11 1011 13 B" | holds |
| 35 | Check yourself Q3: how many values can 10 bits hold, and the largest unsigned one: 1024; 1023 (O3) | S1, S2 | Rows 13 and 14: 2^10 = 1024, 2^10 - 1 = 1023 (recomputed); option a's 1000 and 999 are three decimal digits, S1: "5 digits in a decimal numeration system can represent 100,000 different integer number values, from 0 to 99,999" | holds |
| 36 | Check yourself Q4: one tool shows 0x2F and another 0010 1111: do they hold different contents: no, the same eight bits written two ways (O2, the misconception) | S1, S2 | Row 20; 2 is 0010 and F is 1111 (S1 counting table "Two 2 10", "Fifteen 15 1111 17 F"); option b's 47 recomputed in Runs | holds |
| 37 | Check yourself Q5: why one hex digit stands for exactly four bits: four bits make 2^4 = 16 patterns and hex has 16 digits (O2) | S2, S1 | Row 16. Option b: a byte is eight bits (row 22) | holds |
| 38 | In one minute: the three ideas | S1, S2, S3 | Restate rows 2, 8, 9, 13, 14, 16, 20, 22 and 25 | holds |

Runs:
- `python3 scripts/knowledge_draw.py <argv>` for each `[[picture]]` in `knowledge-src/bits-binary-and-hex/run.toml`, Python 3.14, 2026-12-07; every one exit 0, output byte-identical to the committed file (sha256, first 16 hex digits): register.svg 7289848108ffe7e8, register-states.html 5d023b428469dff5, nibble-states.html 53b0f1fb10a1f77f. `bits` and `bit-states` take no `--expect`. `python3 scripts/knowledge_draw.py folder knowledge-src/bits-binary-and-hex --check`: exit 0. Every stored row of `bit-states` for widths 1 to 8 is compared with an independent place-value reference in `tests/test_knowledge_kit_bits.py` (`test_every_stored_row_equals_the_reference`).
- Worked numbers recomputed by the builder's own script (below), which works from place values and does not import `knowledge_draw.py`: `python3 -I recompute.py site/knowledge/bits-binary-and-hex/index.html`, Python 3.14, 2026-12-07, exit 0, "33 of 33 hold", output sha256 (first 16 hex digits) a3b562acbb7aa148. It also checks that the page holds each stated reading and that the register's buttons start at the drawn pattern 10110110.
- No simulator run (no Verilog in this lesson).

```python
"""Recompute every number on /knowledge/bits-binary-and-hex/ from place values (not knowledge_draw.py)."""
import re, sys
page = open(sys.argv[1], encoding="utf-8").read()
HEX = "0123456789ABCDEF"
def val(bits, base=2):  # sum of digit x weight, weights from the right
    bits = bits.replace(" ", "")
    return sum(HEX.index(d) * base ** k for k, d in enumerate(reversed(bits)))
def hexof(bits):
    bits = bits.replace(" ", ""); bits = "0" * (-len(bits) % 4) + bits
    return "0x" + "".join(HEX[val(bits[i:i + 4])] for i in range(0, len(bits), 4))
def binof(h):
    return " ".join(format(HEX.index(d), "04b") for d in h[2:])
def octof(bits):
    bits = bits.replace(" ", ""); bits = "0" * (-len(bits) % 3) + bits
    return "".join(str(val(bits[i:i + 3])) for i in range(0, len(bits), 3))
def signed(bits):
    bits = bits.replace(" ", ""); return val(bits) - (2 ** len(bits) if bits[0] == "1" else 0)
checks = {
    "1011 0110 = 182": val("1011 0110") == 182 == 128 + 32 + 16 + 4 + 2,
    "1011 0110 = 0xB6": hexof("1011 0110") == "0xB6",
    "1011 = 11 = B, 0110 = 6": val("1011") == 11 == 8 + 2 + 1 and HEX[11] == "B" and val("0110") == 6 == 4 + 2,
    "0xB6 = 11*16+6 = 176+6 = 182": val("B6", 16) == 11 * 16 + 6 == 176 + 6 == 182,
    "0xB6 back to 1011 0110": binof("0xB6") == "1011 0110",
    "1011 0110 octal 266 (010 110 110)": octof("10110110") == "266" and val("266", 8) == 182,
    "1101 = 13 = 8+4+1": val("1101") == 13 == 8 + 4 + 1,
    "weights 1..128": [2 ** k for k in range(8)] == [1, 2, 4, 8, 16, 32, 64, 128],
    "4037 = 4000+30+7": val("4037", 10) == 4037 == 4 * 1000 + 0 * 100 + 3 * 10 + 7,
    "2^1, 2^2, 2^3, 2^4, 2^8": (2, 4, 8, 16, 256) == (2 ** 1, 2 ** 2, 2 ** 3, 2 ** 4, 2 ** 8),
    "8 bits: 0 to 255": val("1" * 8) == 255 == 2 ** 8 - 1 and val("0" * 8) == 0,
    "10 bits: 1024 patterns, largest 1023": 2 ** 10 == 1024 and val("1" * 10) == 1023,
    "Q1 0010 1101 = 45 = 32+8+4+1 = 0x2D": val("0010 1101") == 45 == 32 + 8 + 4 + 1 and hexof("00101101") == "0x2D",
    "Q1 option b: reversed 1011 0100 = 180": val("00101101"[::-1]) == 180,
    "Q2 0x9C = 1001 1100; C = 12 = 8+4; 1011 = 11 = B": binof("0x9C") == "1001 1100" and HEX.index("C") == 12 == 8 + 4,
    "Q3 option a: 3 decimal digits: 1000, 999": 10 ** 3 == 1000 and val("999", 10) == 999,
    "Q4 0x2F = 0010 1111 = 47": binof("0x2F") == "0010 1111" and val("2F", 16) == 47,
    "Q5 2^4 = 16 hex digits": 2 ** 4 == len(HEX) == 16,
    "Try it 100 = 64+32+4 = 0110 0100 = 0x64": format(100, "08b") == "01100100" and 64 + 32 + 4 == 100 and hexof("0110 0100") == "0x64",
    "Try it 0xFF = 1111 1111 = 255 = 2^8-1, signed -1": binof("0xFF") == "1111 1111" and val("FF", 16) == 255 and signed("11111111") == -1,
    "register signed reading -74": signed("10110110") == -74,
    "byte 0x00 to 0xFF, two hex digits": hexof("0" * 8) == "0x00" and hexof("1" * 8) == "0xFF",
    "32-bit word = 8 hex digits": len(hexof("1" * 32)) - 2 == 8,
    "A..F = 10..15": [HEX.index(c) for c in "ABCDEF"] == list(range(10, 16)),
    "a bit pattern in 4 bits: 16 rows": len({format(i, "04b") for i in range(16)}) == 16,
}
# The page states these readings; each must appear.
for want in ["unsigned 182, signed -74, hex 0xB6", "0xB6", "182", "0x64", "1023", "1001 1100", "0x2F"]:
    checks[f"page has {want!r}"] = want in page
# The register's buttons start at the drawn pattern.
start = "".join("1" if p == "true" else "0" for p in re.findall(r'data-kit-bit aria-pressed="(\w+)"', page))
checks["buttons start at 10110110"] = start == "10110110"
for k, ok in checks.items():
    print("ok  " if ok else "FAIL", k)
print(f"{sum(checks.values())} of {len(checks)} hold")
sys.exit(0 if all(checks.values()) else 1)
```

Check pass: independent agent check, 2026-12-07: passed with fixes required; 38 claims checked, 3 sources reopened, 280 states recomputed (the 256-row and 16-row tables and the register's 8 cells, plus 29 worked numbers and quiz answers, by an independent Python reference); findings: (1, must fix) opening the 256-row fold at 390 px makes the page 11 px too wide and clips the hex column, scripts on or off, so the Browser check's "no horizontal overflow" holds only with the fold closed; (2, should fix) the predict moment hides the whole register, and the readout's "The register below holds 1011 0110" sits over blank space: hide only the reading line, or reword; (3, should fix) the stop 4 nibble table shows a signed column (-8 to -1) that no caption names; (4 to 9, notes) step 3's "The register holds 0xB6" goes stale after a bit flip; with scripts off the caption names buttons that are not shown; "register" has no source and cft-08 defines it as flip-flops; "About 14 minutes" counts the 256-row table; K2 and weights below the cells are accepted departures for the blueprint row to record; own bytes 44,656 of 45,000, so fixes must fit 344 bytes. Every quote is in its source word for word (S2's 2^0 and 2^N - 1 differ only in typesetting); neither S1 nor S2 says "byte"; licences as recorded; knowledge_draw folder --check exit 0 and the 3 drawn files are in the page byte for byte with the recorded hashes; tests 419 passed; knowledge_nav --check exit 0; keyboard path run at 390 px and 1280 px; 0 console errors; no C29 word or phrase, no dash, no product, no dated fact, "Free" once.
Domain pass: not needed (not a device, timing, metastability or clock domain crossing lesson).
Browser check: headless Chromium 143.0.7499.193 (Playwright, fresh context per run), 2026-12-07, against `python3 -m http.server` on site/: 390 px and 1280 px, each in light and dark (prefers-color-scheme), each with and without reduced motion (8 runs): 0 console errors or warnings, 0 page errors, 0 failed requests, 0 off-site requests (15 same-origin requests), no horizontal overflow; html.motion set without reduced motion and not set with it. Predict mode, in all 8 runs: before the first press exactly three parts are visibility: hidden, the steps list, the register drawing and the folded 256-row table (each shows 0xB6), keeping their space (at 390 px 299, 106 and 27 px; at 1280 px 109, 152 and 27 px); the bit buttons and the stepper's readout stay visible, the readout reading "The register below holds 1011 0110. Predict its hex and write it down, then press Next."; after Next nothing is hidden. Keyboard only (390 px): Tab reaches Next (19 presses from the top), Enter shows step 1 of 4, ArrowRight walks to step 4 (Next turns off and focus moves to Back), Home returns to step 1; Tab to the bit buttons and Space on bits 7, 6, 5, 4 and 2 gives 0110 0100 with the drawing's slots, reading line "unsigned 100, signed 100, hex 0x64", the lit row and the readout all matching; all bits on gives "unsigned 255, signed -1, hex 0xFF"; each of the eight bits set alone gives 128, 64, 32, 16, 8, 4, 2 and 1; focus outline 3 px solid; kit buttons at least 44 px. Q4 option a with Check gives its "Not quite" text, option c its "Yes" text. Go deeper closed by default. Scripts off (390 px): no kit controls shown, the steps list and the register drawing visible (reading "unsigned 182, signed -74, hex 0xB6"), all five Check yourself reveals visible, no overflow. Screenshots of the picture at 390 px before and after Next and with scripts off were looked at. Not run: a screen reader, print, and the 1280 px keyboard path.
Review by: none, textbook only.

Builder's notes for the check pass and the owner seat (design-architect):

- The `bits` drawer and the kit's register always show three readings, "unsigned", "signed" and "hex"; there is no option for unsigned and hex only. So this page shows a signed reading (for example -74) one lesson before two's complement is taught. The caption names it and points to the next lesson. A drawer option for the readings to show would remove this; it lands in its own pull request, not in a lesson.
- The blueprint row puts the place weights above the cells; the drawer puts the bit number above and the weight below. The page follows the drawer.
- Every reading the register can reach is in the HTML: the 256-row `bit-states` table (19,288 bytes), in a fold under the picture. Its rows count as words in the generated "About N minutes", which reads 14 minutes, against about 9 for the prose alone.
- The predict moment hides the steps list, the register drawing and the folded table (all three show 0xB6), not the bit buttons or the stepper's readout, which states the pattern in words. The drawing cannot be split, because its reading line is part of the drawn SVG.
