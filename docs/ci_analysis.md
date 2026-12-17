# Continuous integration

## 1. Workflow inspection (`.github/workflows/tests.yml`)

| Aspect | Setting | Observation |
|---|---|---|
| Trigger | `on: [push, pull_request]` | Runs on every push to any branch **and** on every pushed tag (pushing tag `corrected` started its own run, #5), and on pull requests. No path filter, so documentation-only commits also run the suite. |
| Runner | `runs-on: ubuntu-latest` | GitHub-hosted Linux VM; "latest" moves over time, so the image is not pinned. Local runs used Windows. |
| Python version | `actions/setup-python@v5`, `python-version: '3.12'` | Matches the brief. Local runs used Python 3.14.7; results were identical (same counts and coverage). |
| Checkout | `actions/checkout@v4` | Clean checkout of the pushed commit, so CI cannot see local, uncommitted files (e.g. `.venv`, helper scripts). |
| Installation | `python -m pip install -r requirements.txt` | Version *ranges* (`pytest>=8,<9`, `pytest-cov>=5,<8`), not pinned versions, and no pip cache: a new minor release can change the environment between runs. |
| Tests | `python -m pytest -v --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml` | Same command as used locally; a failing test makes the step, the job and the run fail. |
| Coverage | branch coverage on, terminal + XML report | **No threshold** (`--cov-fail-under`): a drop in coverage is reported but does not fail the build. |
| Artifact | `actions/upload-artifact@v4`, `if: always()`, name `coverage`, path `coverage.xml` | Uploaded even when tests fail, so coverage of a failing run can still be inspected. |

## 2. Three recorded runs

| # | Purpose | Commit | Result | Evidence |
|---|---|---|---|---|
| 1 | Successful run on the corrected implementation (run #7) | `b7e0e84` | passed (90 tests) | `evidence/18_ci_green_before_fault.png` |
| 2 | Temporary fault pushed (run #8) | `4ad7e69` | failed: 6 failed, 84 passed | `evidence/19_fault_local.txt`, `evidence/19_ci_fault_red.png` |
| 3 | Fault reverted (run #9) | `c5c20e4` | passed (90 tests) | `evidence/20_revert_local.txt`, `evidence/20_ci_restored_green.png` |

**Temporary fault:** `bookstore/pricing.py` line 21, `return 1500` → `return 1000` (non-premium express shipping charged as standard shipping, violating P3). It was introduced in its own commit and removed with `git revert`, so the history shows exactly what was injected and removed.

The CI log of run #8 (Python 3.12.16 on Linux) shows the failing assertions, e.g. `assert 1000 == 1500` where `1000 = shipping_fee(14999, False, True)`. The coverage report in the same failed run still shows **100% statement and 100% branch coverage**: the fault was found by assertions on the right inputs, not by coverage.

**Tests that detected it (6):** `test_P3_shipping_decision_table[DT-S-R7]`, `test_P3_shipping_threshold_boundaries[BV-07-express]`, `test_P4_order_total[EP-express]`, `test_P4_order_total[EP-coupon-express]`, `test_O2_flags_are_passed_to_pricing[express]`, `test_O2_flags_are_passed_to_pricing[coupon-express]`. The starter suite would not have detected it: its only shipping test uses `express=False`.

## 3. How CI supported regression testing

The expanded suite ran automatically on every push without any manual step. The fault was reported within the same push that introduced it, with the failing test names and assertion values in the job log. Because CI checks out a clean copy, the result does not depend on the local environment. The same mechanism had already shown the defects of the original implementation (run #3, red) and their correction (run #4, green) earlier in the project.
