# Online Bookstore testing project
Read the separate student project brief for the authoritative requirements and weekly tasks. Run commands from this directory using Python 3.12.

    python -m pip install -r requirements.txt
    python -m pytest -v
    python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing

The supplied tests are only a starting point. Preserve the original implementation in Git before making changes. Do not treat the implementation as the specification.

## Running the final tests (Ayberk Bayçın, 220315008)

The final report is `report/Bookstore_Testing_Report_Ayberk_Baycin_220315008.pdf` (DOCX also included).

    python -m venv .venv
    .venv\Scripts\activate                 # Linux/macOS: source .venv/bin/activate
    python -m pip install -r requirements.txt
    python -m pytest -v                    # 90 tests, all pass on the corrected code
    python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml

Other experiments (run from this directory):

| What | Command | Output |
|---|---|---|
| Original (defective) implementation | `git checkout baseline -- bookstore` then `python -m pytest -v` (restore with `git checkout corrected -- bookstore`) | failures that reproduce DEF-1..DEF-3; the recorded pre-fix run is `evidence/04_expanded_suite_on_original.txt` (85 tests: 4 failed, 81 passed) |
| Mutation experiment, round 2 | `python mutation/run_mutants.py rerun` | `mutation/results_rerun.md/.csv` |
| Mutation experiment, round 1 | move `tests/test_mutation_followup.py` out of `tests/`, then `python mutation/run_mutants.py rerun1` | `mutation/results_rerun1.md/.csv` |
| Flaky-test demo (repaired) | `python flaky_demo/run_demo.py flaky_demo/demo_isolated.py evidence/flaky_rerun.txt` | 10 seeded runs |
| Flaky-test demo (before repair) | `git show 1830f53:flaky_demo/demo_shared_state.py > flaky_demo/demo_shared_state.py`, then the command above with that file | 10 seeded runs |
| Spec-oracle checks of the test designs | `python evidence/design_checks/oracle.py` and `python evidence/design_checks/dt_check.py` | console |

Git tags: `baseline` = original starter code, `corrected` = code after the three defect fixes.
Folders: `tests/` final suite, `docs/` analysis notes, `evidence/` terminal outputs, coverage XML and CI screenshots, `mutation/` mutant catalogue, runner and results, `flaky_demo/` order-dependence demo (not collected by pytest).
