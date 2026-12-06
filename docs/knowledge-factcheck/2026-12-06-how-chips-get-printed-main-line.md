# Fact check: main line of part 3 (/knowledge/how-chips-get-printed/)

Date: 2026-12-06. Written by the integrator (agent) from a fact-check seat pass (agent check), 2026-12-06.
Never a sign-off or a person's approval. Every source was opened and read on 6 December 2026 (free, no login).
Wikipedia is used only for process background, never for company facts.

Scope: the main line in index.html (H) and the visible text in printing.js (J), as published in this pull
request. The Go deeper layers and Who makes it tables come later and have their own file.

## Sources

- S1: EUV lithography systems, ASML, undated, https://www.asml.com/en/products/euv-lithography-systems
- S2: TWINSCAN NXT:2050i, ASML, undated, https://www.asml.com/en/products/duv-lithography-systems/twinscan-nxt2050i
- S3: TWINSCAN NXE:3400B, ASML, undated, https://www.asml.com/en/products/euv-lithography-systems/twinscan-nxe3400b
- S4: Light and lasers, ASML, undated, https://www.asml.com/en/technology/lithography-principles/light-and-lasers
- S5: Three decades of PAS 5500, ASML, 7 May 2021, https://www.asml.com/en/company/stories/2021/three-decades-of-pas-5500
- S6: The popularity of maturity, ASML, 20 April 2023, https://www.asml.com/en/news/stories/2023/the-popularity-of-maturity
- S7: How immersion lithography saved Moore's Law, ASML, 2 August 2023, https://asml.com/en/news/stories/2023/how-immersion-lithography-saved-moores-law
- S8: Six crucial steps in semiconductor manufacturing, ASML, updated 4 October 2023, https://www.asml.com/en/news/stories/2021/semiconductor-manufacturing-process-steps
- S9: Aligning lithography to the nanometer, ASML, 22 December 2021, https://www.asml.com/en/company/stories/2021/fellow-simon-mathijssen-aligning-lithography-nanometer
- S10: How microchips are made, ASML, undated, https://www.asml.com/en/technology/all-about-microchips/how-microchips-are-made
- S11: Our history, ASML, undated, https://www.asml.com/en/company/about-asml/history
- S12: Photomask, Wikipedia (process background), https://en.wikipedia.org/wiki/Photomask
- S13: Immersion lithography, Wikipedia (process background), https://en.wikipedia.org/wiki/Immersion_lithography
- S14: Ultraviolet, Wikipedia (physics background), https://en.wikipedia.org/wiki/Ultraviolet
- S15: Just How Small Is Nano?, National Nanotechnology Coordination Office, undated, https://www.nano.gov/about-nanotechnology/just-how-small-is-nano/
- S16: What is the Nanoscale, UW-Madison MRSEC, undated, https://education.mrsec.wisc.edu/what-is-the-nanoscale-size-and-scale/
- S17: Clean room PR-13, DLR, undated, https://www.dlr.de/en/images/large-scale-research-facilities/clean-room-pr-13/
- S18: Why EUV Is So Difficult, Semiconductor Engineering, 17 November 2016, https://semiengineering.com/why-euv-is-so-difficult
- S19: Multipatterning, EE Journal, 4 August 2014, https://www.eejournal.com/article/20140804-multipatterning
- S20: Tata group to build the nation's first fab in Dholera, Tata Group, 29 February 2024, https://www.tata.com/newsroom/business/first-indian-fab-semiconductor-dholera
- S21: Tata's India fab reportedly to launch at 90nm instead of 28nm, TrendForce, 20 July 2026, https://www.trendforce.com/news/2026/07/20/news-tatas-india-fab-reportedly-to-launch-at-90nm-instead-of-28nm-commercial-production-delayed-to-mid-2028/
- S22: The machine that is changing the world, Asia Times, 1 September 2021, https://asiatimes.com/2021/09/the-150mn-machine-that-is-changing-the-world/

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Lines smaller than a virus (H) | S16, S1 | "Virus (30-150 nm)"; "resolution of 13 nm" | kept |
| 2 | Field 26 x 33 mm; stencil 4 times bigger; more than 200 wafers an hour (H) | S2 | "full 26 x 33 mm field size"; "4X reduction"; "295 wafers per hour" | kept |
| 3 | After each field the table zips to the next spot, landing in exactly the right place (H) | S3 | Step and Scan system | reworded (was "stops dead still"; scanners move while printing) |
| 4 | Chip factories use machines built like this; the newest ones use mirrors instead of lenses (H) | S8 | "lenses in a DUV system and mirrors in an EUV system" | reworded (was "every chip factory ... from older chips to the newest ones") |
| 5 | Lenses squeeze the picture to a quarter of its width and height (H) | S2 | "4X reduction" | reworded (was "a quarter of its size") |
| 6 | Ultraviolet is invisible and carries more energy (H) | S14 | "The photons of ultraviolet have greater energy than those of visible light" | kept |
| 7 | Mask: pure glass, chrome pattern, see-through cover (H) | S12 | "transparent fused silica plates ... chromium"; "protected from particles by a pellicle" | kept |
| 8 | Small stencil mistakes shrink too (H) | S12 | "reducing pattern sensitivity to imaging errors" | kept |
| 9 | Shorter wave, finer lines (H) | S4 | "The shorter the wavelength of light, the smaller the microchip features" | kept |
| 10 | A hair is about 80,000 nanometres; 700 nm is about a hundredth of a hair (H) | S15 | "A human hair is approximately 80,000-100,000 nanometers wide" (dash in source) | kept |
| 11 | Dozens of layers (H) | S8 | "Chips are made up of dozens of layers." | kept |
| 12 | Layers lined up within a few nanometres using tiny marks (H) | S9 | "Alignment marks"; "overlay performance better than 2 nm" | kept |
| 13 | Four tricks chip factories use (H) | S6 | most chips "are printed on dry lithography machines" | reworded (was "every chip factory uses") |
| 14 | The best deep ultraviolet machines put a thin layer of very pure water under the last lens; light bends in water (H) | S7, S13 | "Immersion DUV systems differ from dry systems"; water "index of refraction is 1.44" | reworded (not every DUV machine is immersion) |
| 15 | Some layers printed three or four times (H) | S18, S19 | "triple or quadruple patterning"; "quad-patterning" | kept |
| 16 | Yellow light in the clean room (H) | S17 | "Yellow lighting prevents accidental exposure of UV-sensitive photoresist layer" | kept |
| 17 | A modern chip can need 60 or more different stencils (H) | S18 | "about 80 to 85 at 7nm"; EUV drops it "into the 60s" | reworded (was "often needs more than 60") |
| 18 | Dholera plans to make chips from 28 to 110 nanometres, starting with the bigger sizes (H) | S20, S21 | "28nm, 40nm, 55nm, 90nm and 110nm"; plan "to begin with 55nm and 90nm" | reworded (was "start with chips of 28 nanometres and bigger") |
| 19 | Those are printed with deep ultraviolet and lamp light, not extreme ultraviolet (H) | S6 | older systems "wavelengths between 193 and 365 nm" | reworded (was "deep ultraviolet light and its water-drop trick") |
| 20 | These chips go into cars, screens, and the power and control parts of phones and many gadgets (H) | S20 | "power management IC, display drivers, microcontrollers"; "automotive, computing, communications" | reworded (was "TVs, washing machines ... radio parts"; not named in the source) |
| 21 | Only one company, ASML in the Netherlands, makes extreme ultraviolet machines (H) | S4, S11 | "a technology entirely unique to ASML"; Veldhoven headquarters | kept (ASML's own statement) |
| 22 | Lamp 365 nm (mercury); deep ultraviolet 193 nm (argon and fluorine laser); extreme ultraviolet 13.5 nm (J) | S4 | "mercury vapor lamp"; "365 nm"; "argon-fluoride (ArF) ... 193 nm"; "13.5 nanometers" | kept |
| 23 | Lamp lines about 350 nm, late 1980s and 1990s, some simple layers still use it, a hundred times thinner than a hair (J) | S5, S15 | PAS 5500/200 "i-line", 0.35 µm, 1991; "lithography of choice for less critical layers" | kept (80,000 / 350 is about 228) |
| 24 | Deep ultraviolet thinnest lines about 40 nm, about five times thinner than its wave (J) | S2 | "down to 40 nm (C-quad)" | kept |
| 25 | Deep ultraviolet prints many layers of almost every chip made today; with the water-drop trick it draws its finest lines (J) | S6 | "even most of the layers on advanced chips, are printed on dry lithography machines" | reworded (was "With the water-drop trick, it prints most layers") |
| 26 | Tin drops hit up to 50,000 times a second; vacuum; mirrors (J) | S1 | "up to 50,000 times per second"; "absorbed by everything, even air"; "multilayer mirrors instead of lenses" | reworded (was "about 50,000") |
| 27 | Extreme ultraviolet thinnest lines about 13 nm (J) | S1 | "resolution of 13 nm" | reworded (was 15) |
| 28 | Extreme ultraviolet prints the tiniest layers of the newest chips (J) | S10 | "used for the most critical layers with the smallest features" | kept |
| 29 | The machine is about as big as a bus and travels in about 40 shipping containers (J) | S22 | "roughly the size of a bus"; "40 shipping containers, 20 trucks and three Boeing 747s" | kept (press source; no ASML page found stating it) |
