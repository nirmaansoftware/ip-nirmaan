"""Build once, run the same test with many seeds, and report."""
import subprocess

subprocess.run(["verilator", "--binary", "--timing", "-j", "4", "clamp_tb.sv", "-o", "clamp"],
               check=True, capture_output=True)

failed = []
seeds = range(1, 11)
for seed in seeds:
    out = subprocess.run(["./obj_dir/clamp", f"+verilator+seed+{seed}"],
                         capture_output=True, text=True, timeout=60).stdout
    lines = [line for line in out.splitlines() if line.startswith(("PASS", "FAIL"))]
    verdict = lines[0] if lines else "FAIL no verdict printed"
    if verdict != "PASS":
        failed.append(seed)
        print(f"seed {seed}: {verdict}")

print(f"{len(seeds) - len(failed)} of {len(seeds)} seeds passed")
