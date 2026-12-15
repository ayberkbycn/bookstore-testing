# Controlled mutation experiment

## 1. Setup

- **Baseline:** corrected implementation (git tag `corrected`); the starter suite and the expanded suite both pass on it before any mutant is applied (the runner aborts otherwise).
- **Mutants:** 20 single-change mutants, listed in `mutation/mutants.py`, using four operator classes: relational (ROR, 8), arithmetic (AOR, 3), Boolean/logical (BOR, 4) and constant replacement (CR, 5).
- **Procedure:** `mutation/run_mutants.py` applies one mutant, runs the **starter suite** (`tests/test_starter.py`) and the **expanded suite** (all of `tests/`) separately with a 60 s timeout each, records the failing (killing) tests, restores the file and verifies the restore with SHA-256. No mutant is ever committed.
- **Classification:** *killed* (at least one test fails), *survived* (all pass), *equivalent* (survived and proven equivalent by reasoning, see §4), *invalid* (mutant does not load or collect), *timeout*.
- **Mutation score** = killed / (killed + non-equivalent survived) × 100. Equivalent, invalid and timeout mutants are excluded and reported separately.
- **Reproduce:** `python mutation/run_mutants.py round1` (expanded suite without `tests/test_mutation_followup.py`), then `python mutation/run_mutants.py round2`.

Full per-mutant tables with every killing test: `mutation/results_round1.md/.csv`, `mutation/results_round2.md/.csv`.

## 2. Results

| Suite | Round | Killed | Survived (non-equiv.) | Equivalent | Invalid | Timeout | Mutation score |
|---|---|---|---|---|---|---|---|
| Starter (2 tests) | 1 | 2 | 17 | 1 | 0 | 0 | 2 / 19 = **10.5%** |
| Expanded (85 tests) | 1 | 17 | 2 | 1 | 0 | 0 | 17 / 19 = **89.5%** |
| Expanded + follow-up (90 tests) | 2 | 19 | 0 | 1 | 0 | 0 | 19 / 19 = **100.0%** |

The starter suite kills only M09 (`if premium:` → `if not premium:`, killed by `test_standard_shipping`) and M16 (`-=` → `+=` on stock, killed by `test_order_reduces_stock`). It does not kill a single relational-operator mutant, including M02 and M15, which re-introduce DEF-1 and DEF-2.

## 3. Round-1 survivors and the tests designed for them

| Mutant | Change | Why it survived | Follow-up test (round 2) | Round 2 |
|---|---|---|---|---|
| M17 | `orders.py:17` `self.stock[sku] -= quantity` → `self.stock['A'] -= quantity` | Every stock assertion in the expanded suite ordered SKU `A`, so "decrease the ordered SKU" and "always decrease A" were indistinguishable. Orders for SKU `C` only checked the total. | `test_O2_stock_decreases_only_for_the_ordered_sku[MUT-M17-C7]`: orders 7 of `C` and compares the **whole** inventory | killed |
| M20 | `orders.py:32` `+= order['quantity']` → `+= 2` | Every cancellation test used quantity 2, so restoring the real quantity and restoring a constant 2 gave the same stock. | `test_O3_cancel_restores_exactly_the_ordered_quantity[MUT-M20-A1/A5/C7]`: cancels orders of 1, 5 and 7 units | killed |

Both survivors pointed to monotonous test **data**, not to a missing requirement or an untested line: lines 17 and 32 were executed by many tests in round 1.

## 4. Equivalent mutant

**M05** `pricing.py:8` `if coupon:` → `if coupon or premium:`. Line 8 is reached only when line 6 `if premium:` evaluated to False, so `premium` is always False at line 8 and `coupon or premium` equals `coupon` for every input. No test can distinguish it; it is excluded from the score. It is the only mutant classified as equivalent. All other survivors were treated as non-equivalent until a test killed them.

## 5. Coverage versus mutation score

| Suite | Statement cov. | Branch cov. | Mutation score |
|---|---|---|---|
| Starter | 60.0% | 42.3% | 10.5% |
| Expanded, round 1 | 100% | 100% | 89.5% |
| Expanded + follow-up, round 2 | 100% | 100% | 100.0% |

Coverage measures whether code was **executed**; the mutation score measures whether the tests **notice when the code is wrong**. In round 1 the expanded suite already had 100% statement and branch coverage, yet two mutants survived on fully covered lines, because no assertion could tell the mutant from the original with the data used. Raising the mutation score from 89.5% to 100% required no new coverage at all, only different inputs and stronger assertions (whole-inventory comparison). The starter suite shows the same gap at a larger scale: 60% of statements executed, but only 10.5% of non-equivalent faults detected.

## 6. Troubleshooting note

The first version of the runner reported M17 as *killed*, although applying M17 by hand made all 85 tests pass. Cause: Python validates cached bytecode (`bookstore/__pycache__`) only by source modification time (whole seconds) and file size. M16, M17 and the original `orders.py` have exactly the same length, and they were rewritten within the same second, so the M17 run reused the compiled M16 mutant. Fix: the runner deletes `bookstore/__pycache__` before every test run and starts Python with `-B` and `PYTHONDONTWRITEBYTECODE=1`. All reported results come from the fixed runner.

A second, unrelated problem occurred while adding the follow-up tests: the helper script *copied* `test_mutation_followup.py` into `tests/` while the original stayed in a staging folder. Running `python -m pytest` from the project root collected both files and stopped with pytest's "import file mismatch" error (two test modules with the same basename). No code had been changed (`git diff corrected -- bookstore` was empty) and round 1 had already completed. Fix: the file was *moved* instead of copied and the stale `__pycache__` folders were removed; round 2 was then run normally.
