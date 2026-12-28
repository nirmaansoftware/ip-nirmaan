"""Build once, run the same test with many seeds, and report."""
import subprocess

subprocess.run(["verilator", "--binary", "--timing", "-j", "4", "clamp_tb.sv", "-o", "clamp"],
               check=True, capture_output=True)

failed = []
seeds = range(1, 11)
for seed in seeds:
    try:
        run = subprocess.run(["./obj_dir/clamp", f"+verilator+seed+{seed}"],
                             capture_output=True, text=True, timeout=60)
        lines = [line for line in run.stdout.splitlines() if line.startswith(("PASS", "FAIL"))]
        verdict = lines[0] if lines else "FAIL no verdict printed"
        if run.returncode != 0:
            verdict = f"FAIL exit code {run.returncode}"
    except subprocess.TimeoutExpired:
        verdict = "FAIL time limit reached"
    if verdict != "PASS":
        failed.append(seed)
        print(f"clamp_tb seed {seed}: {verdict}")

print(f"{len(seeds) - len(failed)} of {len(seeds)} seeds passed")
