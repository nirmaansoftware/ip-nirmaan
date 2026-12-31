# Fact check: Knowledge Start practice (/knowledge/)

Date: 2026-12-31. Written by the builder (agent). Check pass by independent checker (agent check), 2026-12-31.

Misconception: that a likely first guess is enough, without tracing each case.
Figures and code: original. Drawn from the concept; nothing traced or copied.

The six cards reuse claims from published lessons. The worked inputs are
original teaching examples. The yield is hypothetical, the RTL is a hand
trace and the AXI table is a simplified exercise on one channel.

## Sources

Each worked solution on the page links to the matching lesson's Sources and
dates section. Rows name the source here and the lesson claim row it reuses
(`slug#row`).

- S1: Wikipedia contributors, Semiconductor intellectual property core, Wikipedia, undated, https://en.wikipedia.org/wiki/Semiconductor_intellectual_property_core. Access: free, no login, read on 2026-12-31. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.
- S2: Cadence Design Systems, Form 10-K for fiscal year ended 31 December 2024, SEC, 2025, https://www.sec.gov/Archives/edgar/data/813672/000081367225000024/cdns-20241231.htm. Access: free, no login, read on 2026-12-31. Licence: not stated. Copyright notice: none seen in the passages read (Item 1); used as: cited, not quoted.
- S3: Lessons in Electric Circuits, Volume IV (Digital), chapter 3 "Logic Gates", Tony R. Kuphaldt, undated (copyright 2000-2023), https://www.ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_3.html. Access: free, no login, read on 2026-12-07 (opened with WebFetch; the same URL's text also read locally to check each quote word for word). Licence: CC BY ("under the terms and conditions of the CC BY License", page footer; its link goes to the book's Appendix 3, https://www.ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_A3.html, which names CC BY 4.0, https://creativecommons.org/licenses/by/4.0/); used as: cited, not quoted. Reopened 2026-12-31 for this page.
- S4: Krishnendu Chakrabarty, Mukesh Agrawal, Sergej Deutsch, Brandon Noia, Ran Wang and Fangming Ye (Duke University), Test and Design-for-Testability Solutions for 3D Integrated Circuits, invited paper, IPSJ Transactions on System LSI Design Methodology, volume 7, pages 56 to 73, Information Processing Society of Japan, released 2014-08-04, DOI 10.2197/ipsjtsldm.7.56. Record page https://ipsj.ixsq.nii.ac.jp/records/102565, PDF https://ipsj.ixsq.nii.ac.jp/record/102565/files/IPSJ-TSLDM0700008.pdf. Access: free, no login (the record page marks it open access), read on 2026-12-09 (curl, HTTP 200, 2,156,599 bytes, sha256 f25de94e8c1e91a4...; read in full with pdftotext; the site's robots.txt allows the record and file paths, and no terms page found forbids automated reading). Licence: not stated. Copyright notice: Copyright (c) 2014 by the Information Processing Society of Japan (record page; the same notice in each page footer); used as: cited, not quoted. Locators are the journal's page numbers (PDF page 1 is page 56) and section numbers. Reopened 2026-12-31 for this page.
- S5: Dean L. Lewis and Hsien-Hsin S. Lee (Georgia Institute of Technology), A Scan-Island Based Design Enabling Pre-bond Testability in Die-Stacked Microprocessors, International Test Conference 2007, paper 21.2, a copy on a Georgia Tech reading-group page, https://sites.cc.gatech.edu/systems/architecture/arch-beer/fall2007/dean.pdf. Access: free, no login, read on 2026-12-09 (curl, HTTP 200, application/pdf, 8 pages, sha256 8edff662474e4b23...; read in full with pdftotext; the host has no robots.txt, HTTP 404). Licence: not stated. Copyright notice: 1-4244-1128-9/07/$25.00 (c) 2007 IEEE, on page 1; used as: cited, not quoted. Locators are the paper's page numbers and section titles. Reopened 2026-12-31 for this page.
- S6: Anantha Chandrakasan (instructor), 6.111 Introductory Digital Systems Laboratory, Spring 2006, lecture L3 "Introduction to Verilog (Combinational Logic)" (slides), MIT OpenCourseWare, 2006. Copyright notice: "(c) 2001-2026 Massachusetts Institute of Technology" (course page footer). URL: https://ocw.mit.edu/courses/6-111-introductory-digital-systems-laboratory-spring-2006/c980dc163d6d7e9739a76e002c6ce861_l3_combi_veri.pdf. Access: free, no login, read on 2026-12-08 (curl, HTTP 200; all 27 PDF pages read as text with pdftotext). Licence: CC BY-NC-SA 4.0, https://creativecommons.org/licenses/by-nc-sa/4.0/ (the course page's licence link, https://ocw.mit.edu/courses/6-111-introductory-digital-systems-laboratory-spring-2006/, read the same day); used as: cited, not quoted. Locators are the slide numbers printed in each slide's footer, with the slide's title. Reopened 2026-12-31 for this page.
- S7: lowRISC contributors, "lowRISC Verilog Coding Style Guide" (VerilogCodingStyle.md), lowRISC style-guides repository on GitHub, last changed 2026-11-25 (commit 23b3893). Copyright notice: none shown in the file. URL: https://github.com/lowRISC/style-guides/blob/master/VerilogCodingStyle.md. Access: free, no login, read on 2026-12-08 (the raw markdown with curl, HTTP 200; sections "Preferred SystemVerilog Constructs", "Sequential Logic (Latches)", "Sequential Logic (Registers)", "Don't Cares (`X`'s)", "Combinational Logic" and "Case Statements" read in full). Licence: CC BY 4.0, https://creativecommons.org/licenses/by/4.0/ (the repository's LICENSE file, read the same day, is the CC BY 4.0 legal code); used as: cited, not quoted. Reopened 2026-12-31 for this page.
- S8: Wilson Snyder and contributors, Verilator manual, "Errors and Warnings" (page title "Errors and Warnings - Verilator Devel 5.055 documentation"), verilator.org, 2026. Copyright notice: "(c) Copyright 2026 by Wilson Snyder, under LGPL-3.0 or Artistic-2.0." URL: https://verilator.org/guide/latest/warnings.html. Access: free, no login, read on 2026-12-08 (curl, HTTP 200; entries ALWCOMBORDER, ALWNEVER, CASEINCOMPLETE and LATCH read in full). Licence: LGPL-3.0 or Artistic-2.0, as the notice states (not a Creative Commons licence, so not open for reuse under the quoting rule); used as: cited, not quoted. The manual is for 5.055; the run used 5.053 (Runs), whose own messages are quoted from our log. Reopened 2026-12-31 for this page.
- S9: Verilator authors, Verilator user's guide: Simulating, coverage analysis, Verilator, undated, https://verilator.org/guide/latest/simulating.html. Access: free, no login, read on 2026-12-28. Licence: LGPL-3.0 or Artistic-2.0, as the page footer states. Copyright notice: Copyright 2026 by Wilson Snyder; used as: cited, not quoted. Reopened 2026-12-31 for this page.
- S10: Wikibooks contributors, Digital Circuits/Latches, Wikibooks, last edited 5 February 2024 (revision 4368408). Copyright notice: none shown beyond the licence line ("Text is available under the Creative Commons Attribution-ShareAlike License; additional terms may apply."). URL: https://en.wikibooks.org/wiki/Digital_Circuits/Latches. Access: free, no login, read on 2026-12-08 (curl, HTTP 200; the whole page read as text). Licence: CC BY-SA 4.0, https://creativecommons.org/licenses/by-sa/4.0/ (the footer link); used as: cited, not quoted. Reopened 2026-12-31 for this page.
- S11: Arm, AMBA AXI and ACE Protocol Specification (ARM IHI 0022E), Arm, 2013, https://documentation-service.arm.com/static/5f915b62f86e16515cdc3b1c. Access: free, no login, read on 2026-12-28. Licence: all rights reserved. Copyright notice: Copyright Arm; all rights reserved; used as: cited, not quoted. Reopened 2026-12-31 for this page.
- S12: lowRISC contributors, Verification methodology, OpenTitan, undated, https://opentitan.org/book/doc/contributing/dv/methodology/index.html. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0 (project documentation). Copyright notice: Copyright lowRISC contributors; used as: cited, not quoted. Reopened 2026-12-31 for this page.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Check yourself Q1: A design | S1, S2; what-is-chip-ip#1, what-is-chip-ip#3 | Question: what does the licence let the team use. Usage rights to the design; a physical chip is a different deliverable. Both hints. | holds |
| 2 | The team gets design files and permission, and must integrate the block; the room floor plan is our own illustration | S1, S2 | S1 intro, soft and hard cores; S2 Item 1, customers integrate IP into their designs. | holds |
| 3 | Check yourself Q2: Both | S3; gates-and-truth-tables#5, gates-and-truth-tables#8 | Question: A = 1, B = 0, which lamps light. OR and XOR sections; both hints. | holds |
| 4 | Check yourself Q3: OR only | S3; gates-and-truth-tables#9 | Question: A = 1, B = 1, which lamps light. All table cells and hints. | holds |
| 5 | With both switches on, the OR rule is met but the exactly-one rule for XOR is not | S3 | OR and XOR sections. | reworded: "two switches" now says both are on |
| 6 | Check yourself Q4: 81% | S4, S5; known-good-die#13, known-good-die#15, known-good-die#20 | Question: expected yield of two independent 90% dies, no assembly faults. 0.90 times 0.90; the 100, 90, 81 walk and three hints. | holds |
| 7 | Testing first can keep a bad die from wasting a good partner | S4 | Pages 56 and 57, test before bonding. | holds |
| 8 | Check yourself Q5: 1 | S6, S7, S8, S10; accidental-latch#17, accidental-latch#22 | Question: what is y in simulation. Disabled path assigns nothing, so y keeps 1; `else y = 0;` drives it. Both hints; also the run below. | holds |
| 9 | Check yourself Q6: Wait | S11; axi-five-channels#7 | Question: edge 1, VALID 0, READY 1. A3.2.1, both must be high. | holds |
| 10 | Check yourself Q7: Wait | S11; axi-five-channels#2, axi-five-channels#7 | Question: edge 2, VALID 1, READY 0. A3.2.1, VALID and data stay until accepted. | holds |
| 11 | Check yourself Q8: Transfer | S11; axi-five-channels#7 | Question: edge 3, VALID 1, READY 1. A3.2.1. Table and the line that an earlier READY cannot be saved. | holds |
| 12 | Both signals are high, so the transfer happens at this edge | S11 | A3.2.1. | reworded: the hint said waiting would miss the transfer |
| 13 | Check yourself Q9: Long write | S9, S12; crosses-and-holes#4, crosses-and-holes#6, crosses-and-holes#7 | Question: which case adds coverage. Counts 2, 1, 1, 0 with one hit filling a bin; three of four cells; a repeat adds no combination. | holds |

Runs: `iverilog -g2012 -Wall` then `vvp -n` on the card's always_comb example, Icarus Verilog 13.0, exit 0, output sha256 032504ad0538a0d56dc12227d00fc50b7d9608eacde3bea4171d0f83e930db0a: y stays 1 after enable and a fall. The checker also ran Verilator 5.052 (warns LATCH) and Yosys 0.69+post (stops with a latch error).

Check pass: independent checker (agent), 2026-12-31, sources S1 to S12 reopened (its list counted the two Verilator pages as one); one hint and one sentence reworded.

The practice tests cover the answer key, gate and bus tables, cross counts,
source links, script loading and retry feedback. Chromium and headless
WebKit were exercised at 320, 390 and 1280 CSS pixels, with reduced motion,
keyboard input and a separate run blocking external scripts. No physical
iOS device was used.
