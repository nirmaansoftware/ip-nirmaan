# Assumptions and over-constraint: sources and runs

Not deployed. The example on /knowledge/assumptions-and-over-constraint/ is over.sv. knowledge-src/assumptions-and-over-constraint/over.sv, 2026-12-28, SBY with smtbmc and z3 from the OSS CAD Suite: mode bmc depth 6 failed; with -DTOO_STRONG it passed; mode cover depth 6 with -DTOO_STRONG left the cover unreached. A module with assume(x), assume(!x) and assert(0), mode bmc depth 5, ended in ERROR, rc=16. The page shows selected lines of the report.
