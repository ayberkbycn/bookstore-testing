"""Run a demo test module repeatedly in a seeded random test order.

Usage: python flaky_demo/run_demo.py flaky_demo/demo_shared_state.py OUT_FILE [RUNS]

Run i uses random seed i to shuffle the test order (the same mechanism a
random-order plugin such as pytest-randomly uses). pytest executes node IDs
in the order they are given on the command line. Seeds are recorded, so every
run can be reproduced exactly.
"""
import random
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TESTS = ["test_initial_stock_is_five",
         "test_place_order_reduces_stock",
         "test_unknown_order_cannot_be_shipped"]


def main(module, out_file, runs=10):
    lines = [f"Module: {module}", f"Runs: {runs} (seed = run number)", ""]
    passed_runs = 0
    for seed in range(1, runs + 1):
        order = TESTS[:]
        random.Random(seed).shuffle(order)
        ids = [f"{module}::{t}" for t in order]
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *ids],
                           cwd=ROOT, capture_output=True, text=True)
        summary = r.stdout.strip().splitlines()[-1].strip("= ")
        failed = re.findall(r"^FAILED \S+::(\w+)", r.stdout, re.M)
        ok = r.returncode == 0
        passed_runs += ok
        lines.append(f"run {seed:2}  seed={seed:2}  {'PASS' if ok else 'FAIL'}  "
                     f"order={' -> '.join(t.replace('test_', '') for t in order)}  [{summary}]"
                     + (f"  failed: {', '.join(failed)}" if failed else ""))
    lines += ["", f"Result: {passed_runs}/{runs} runs passed, {runs - passed_runs}/{runs} failed"]
    Path(ROOT / out_file).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 10)
