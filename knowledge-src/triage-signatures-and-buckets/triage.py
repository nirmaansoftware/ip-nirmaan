"""Group failing runs by a signature made from their first error line."""
import re

first_errors = {
    "seed 3":  "ERROR @ 1520 scb: id 4 expected 0x1f got 0x00",
    "seed 8":  "ERROR @ 9310 scb: id 2 expected 0xa7 got 0x00",
    "seed 11": "ERROR @ 640 mon: valid dropped before ready on port 1",
    "seed 19": "ERROR @ 2205 scb: id 7 expected 0x33 got 0x00",
    "seed 23": "ERROR @ 480 mon: valid dropped before ready on port 3",
    "seed 31": "FATAL @ 100000 top: timeout, 2 requests still open",
}


def signature(line):
    line = re.sub(r"@ \d+", "@ T", line)           # the time
    line = re.sub(r"0x[0-9a-f]+", "HEX", line)     # data values
    return re.sub(r"\b\d+\b", "N", line)           # ids, ports, counts


buckets = {}
for run, line in first_errors.items():
    buckets.setdefault(signature(line), []).append(run)

for text, runs in sorted(buckets.items(), key=lambda item: -len(item[1])):
    print(f"{len(runs)} x {text}")
    print("    example to open:", runs[0])
