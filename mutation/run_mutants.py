"""Controlled mutation experiment runner.

Usage (from bookstore_project, on the corrected implementation):
    python mutation/run_mutants.py ROUND_LABEL

For every mutant in mutation/mutants.py it
  1. applies exactly one change to one line (refuses if the original text
     is not on that line exactly once -> classified 'invalid'),
  2. runs the STARTER suite (tests/test_starter.py) and the EXPANDED suite
     (all of tests/) separately, each with a timeout,
  3. records which tests killed it,
  4. restores the original file byte-for-byte and verifies the restore.
Bytecode caching is disabled so that no run can execute a stale mutant.
Results: mutation/results_<ROUND_LABEL>.md and .csv
"""
import csv
import hashlib
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mutation"))
from mutants import MUTANTS, EQUIVALENT  # noqa: E402

SUITES = {"starter": ["tests/test_starter.py"], "expanded": ["tests"]}
TIMEOUT = 60


def run_suite(paths):
    # Stale bytecode can make Python run a previous mutant: delete the cache
    # and forbid writing a new one (-B, PYTHONDONTWRITEBYTECODE).
    shutil.rmtree(ROOT / "bookstore" / "__pycache__", ignore_errors=True)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    cmd = [sys.executable, "-B", "-m", "pytest", "-q", "-rf", "-p", "no:cacheprovider", *paths]
    try:
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=TIMEOUT, env=env)
    except subprocess.TimeoutExpired:
        return "timeout", []
    killers = re.findall(r"^FAILED (\S+)", r.stdout, re.M)
    if r.returncode == 0:
        return "survived", []
    if r.returncode == 1 and killers:
        return "killed", [k.split("::", 1)[1] for k in killers]
    return "invalid", []            # collection/import/syntax error


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main(label):
    for name, paths in SUITES.items():
        status, _ = run_suite(paths)
        if status != "survived":
            sys.exit(f"Baseline {name} suite does not pass on the current code ({status}). Aborting.")
    rows = []
    for mid, rel, line, old, new, op in MUTANTS:
        path = ROOT / rel
        original = path.read_bytes()
        before = digest(path)
        lines = original.decode("utf-8").split("\n")
        target = lines[line - 1]
        row = {"id": mid, "file": rel, "line": line, "operator": op,
               "original": old, "mutated": new}
        if target.count(old) != 1:
            for s in SUITES:
                row[s], row[s + "_killers"] = "invalid", ""
        else:
            lines[line - 1] = target.replace(old, new)
            try:
                path.write_bytes("\n".join(lines).encode("utf-8"))
                for s, paths in SUITES.items():
                    status, killers = run_suite(paths)
                    if status == "survived" and mid in EQUIVALENT:
                        status = "equivalent"
                    row[s] = status
                    row[s + "_killers"] = "; ".join(killers)
            finally:
                path.write_bytes(original)
            if digest(path) != before:
                sys.exit(f"Restore check failed for {rel} after {mid}. Stop and inspect.")
        rows.append(row)
        print(f"{mid} {rel}:{line} {op:3}  starter={row['starter']:10} expanded={row['expanded']}")

    out = ROOT / "mutation"
    with open(out / f"results_{label}.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    def score(suite):
        c = {k: sum(r[suite] == k for r in rows)
             for k in ("killed", "survived", "equivalent", "invalid", "timeout")}
        denom = c["killed"] + c["survived"]
        c["score"] = 100.0 * c["killed"] / denom if denom else 0.0
        return c

    md = [f"# Mutation results: {label}", "",
          "Implementation: corrected (tag `corrected`). One mutant applied at a time; "
          "file restored and SHA-256 verified after every mutant.", "",
          "| ID | File:line | Op | Original | Mutated | Starter | Expanded | Expanded suite: killing tests |",
          "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        k = r["expanded_killers"].split("; ")
        shown = "; ".join(k[:3]) + (f" (+{len(k) - 3} more)" if len(k) > 3 else "")
        md.append(f"| {r['id']} | {r['file'].split('/')[-1]}:{r['line']} | {r['operator']} | "
                  f"`{r['original']}` | `{r['mutated']}` | {r['starter']} | {r['expanded']} | {shown} |")
    md += ["", "Starter-suite killing tests:", ""]
    md += [f"- {r['id']}: {r['starter_killers']}" for r in rows if r["starter_killers"]]
    md += ["", "| Suite | Killed | Survived (non-equiv.) | Equivalent | Invalid | Timeout | Mutation score |",
           "|---|---|---|---|---|---|---|"]
    for s in SUITES:
        c = score(s)
        md.append(f"| {s} | {c['killed']} | {c['survived']} | {c['equivalent']} | {c['invalid']} | "
                  f"{c['timeout']} | {c['killed']}/({c['killed']}+{c['survived']}) = **{c['score']:.1f}%** |")
    md += ["", "Equivalent mutants (justified):", ""]
    md += [f"- {k}: {v}" for k, v in EQUIVALENT.items()]
    (out / f"results_{label}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md[-(len(SUITES) + 6):]))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "run")
