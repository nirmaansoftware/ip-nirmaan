# Fact check: Knowledge Start practice (/knowledge/)

Date: 2026-12-31. Builder check of the nine answers on the home page.

The six cards reuse claims from published lessons. The worked inputs are
original teaching examples. The yield is hypothetical, the RTL is a hand
trace and the AXI table is a simplified exercise on one channel.

## Sources

Under section 3 of [Knowledge rules](../../KNOWLEDGE_RULES.md), each
reference below names the lesson record and its claim row. Those records
contain the external citations and source locators. Each worked solution
links readers to the corresponding lesson's Sources and dates section.

- [what-is-chip-ip](../what-is-chip-ip.md) covers licensing and reuse.
- [gates-and-truth-tables](../gates-and-truth-tables.md) defines OR and XOR.
- [known-good-die](../known-good-die.md) covers independent yield and screening.
- [accidental-latch](../accidental-latch.md) traces incomplete assignments.
- [axi-five-channels](../axi-five-channels.md) cites Arm IHI 0022E, A3.2.1.
- [crosses-and-holes](../crosses-and-holes.md) covers combinations and bin hits.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Check yourself Q1: A design | what-is-chip-ip#1, what-is-chip-ip#3 | The licence gives usage rights to the IP design. A physical chip is a different deliverable. | holds |
| 2 | Check yourself Q2: Both | gates-and-truth-tables#5, gates-and-truth-tables#8 | With 1 and 0, at least one input is high and the two inputs differ. | holds |
| 3 | Check yourself Q3: OR only | gates-and-truth-tables#9 | With 1 and 1, OR remains high and XOR falls to zero. With 0 and 0 both are low. | holds |
| 4 | Check yourself Q4: 81% | known-good-die#13, known-good-die#15, known-good-die#20 | Both dies must work. Independent outcomes and faultless assembly give 0.90 times 0.90 = 0.81. Screening can avoid wasting the other die. | holds |
| 5 | Check yourself Q5: 1 | accidental-latch#17, accidental-latch#22 | The enabled assignment wrote 1. The disabled path leaves y alone even when a falls. An explicit else assigns a disabled value. | holds |
| 6 | Check yourself Q6: Wait | axi-five-channels#7 | At edge 1 READY is high but VALID is low. No transfer. | holds |
| 7 | Check yourself Q7: Wait | axi-five-channels#2, axi-five-channels#7 | At edge 2 READY is low. VALID and the payload must be held until acceptance. | holds |
| 8 | Check yourself Q8: Transfer | axi-five-channels#7 | Edge 3 is the first rising edge with VALID and READY both high. | holds |
| 9 | Check yourself Q9: Long write | crosses-and-holes#4, crosses-and-holes#6, crosses-and-holes#7 | Count the four observations by size. Reads give 2 short and 1 long. Writes give 1 short and 0 long. Only the long write fills a new bin. | holds |

## Checks

The builder checked these examples against the six cited records and
recomputed the results. This home-page check reuses their evidence. It
does not claim a fresh independent review of their external sources.

The practice tests cover the answer key, gate and bus tables, cross counts,
source links, script loading and retry feedback. Chromium and headless
WebKit were exercised at 320, 390 and 1280 CSS pixels, with reduced motion,
keyboard input and a separate run blocking external scripts. No physical
iOS device was used.
