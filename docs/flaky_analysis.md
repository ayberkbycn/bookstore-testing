# Test reliability: order-dependent (flaky) test demonstration

## 1. Setup

The demonstration lives in `flaky_demo/` and is **separate from the project suite**: its module names do not match pytest's `test_*.py` discovery pattern, so `python -m pytest` and the CI workflow never collect it (the main suite still reports 90 tests). It is run only through `flaky_demo/run_demo.py`.

`run_demo.py` runs the demo module 10 times. In run *i* the order of the three tests is shuffled with `random.Random(i)` (seed = run number) and passed to pytest as explicit node IDs, which pytest executes in the given order. This is the same mechanism a random-order plugin such as pytest-randomly uses, but needs no extra dependency, and every run is reproducible from its seed.

## 2. Before repair: shared state (`flaky_demo/demo_shared_state.py`, commit "Add flaky test demo (before repair)")

All three tests used one module-level `STORE = Bookstore({"A": 5})`:

- `test_initial_stock_is_five` asserts the stock is 5;
- `test_place_order_reduces_stock` places an order of 2 and asserts the stock is 3;
- `test_unknown_order_cannot_be_shipped` expects `KeyError`.

**Cause:** `test_place_order_reduces_stock` changes the shared inventory. Whenever it runs *before* `test_initial_stock_is_five`, that test sees 3 instead of 5 and fails. The production code is correct; the test outcome depends only on execution order. Each test passes when run alone.

**Result (10 runs):** see `evidence/21_flaky_before_10_runs.txt`: **3/10 runs passed, 7/10 failed**. Every failure is `test_initial_stock_is_five`, and every failing run has `place_order_reduces_stock` before `initial_stock_is_five`.

## 3. Repair: test isolation (`flaky_demo/demo_isolated.py`)

The module-level object was replaced by a pytest fixture that creates a fresh `Bookstore` for every test. Assertions, inputs and expected values are unchanged; nothing was skipped, retried, re-ordered or weakened. The flaky version was removed from the working tree in the same commit and remains only in the Git history as the "before" evidence, so no intentionally unstable test is left in the final project.

**Result (10 runs, same seeds and therefore the same orders):** see `evidence/22_flaky_after_10_runs.txt`: **10/10 runs passed**.

## 4. Lesson for the main suite

The project suite was written with the same rule from the start: every test in `tests/test_orders.py` and `tests/test_mutation_followup.py` receives its own `Bookstore` through the `shop` fixture, and `tests/test_pricing.py` uses only pure functions. Invalid-operation tests compare deep copies of stock and orders before and after the call, so a leak of state between tests would also be visible there.
