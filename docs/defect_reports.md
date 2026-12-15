# Defect reports

All failures below were recorded **before any code was changed**.
Evidence: `evidence/04_expanded_suite_on_original.txt` (local run, 4 failed / 81 passed)
and `evidence/06_ci_expanded_suite_red.png` (CI run #3, commit `7ad241d`).
The original implementation is preserved at tag `baseline` (commit `0fb5c89`).

## Summary

| ID | Requirement | Location | Failing tests | Severity |
|---|---|---|---|---|
| DEF-1 | P2 (premium 15% at **at least** 10 000) | `bookstore/pricing.py`, line 4 | `test_P2_discount_threshold_boundaries[BV-05]`, `test_P4_order_total[BV-10]` | Medium: customer overcharged by 5% at the boundary |
| DEF-2 | O1 (ordering **exactly** the available stock is permitted) | `bookstore/orders.py`, line 14 | `test_O2_valid_quantity_boundaries[BV-Q5]` | Medium: last units of a SKU can never be sold |
| DEF-3 | O3, O4 (only PLACED orders can be cancelled; SHIPPED is terminal) | `bookstore/orders.py`, lines 29–30 | `test_O4_terminal_states_reject_transitions[ST-10]` | High: shipped goods are returned to stock, inventory becomes wrong |

Four failing tests map to three defects: BV-05 and BV-10 expose the same fault,
once directly in `discount_rate` and once through `order_total`.

---

## DEF-1: Premium discount threshold is exclusive instead of inclusive

- **Requirement (P2):** "Premium customers receive 15% discount for subtotals of *at least* 10,000 cents, otherwise 10%."
- **Reproducing tests:**
  - `tests/test_pricing.py::test_P2_discount_threshold_boundaries[BV-05]`
  - `tests/test_pricing.py::test_P4_order_total[BV-10]`
- **Steps:** `discount_rate(10000, premium=True, coupon=False)`; `order_total(10000, True, False, False)`
- **Expected:** rate `15`; total `10000 − 1500 + 500 = 9000`
- **Actual:** rate `10`; total `9500`
- **Cause:** the condition uses a strict comparison: `if premium and subtotal > 10000:`
- **Proposed correction:** `if premium and subtotal >= 10000:`
- **Why other tests passed:** BV-04 (9 999) and BV-06 (10 001) behave the same under `>` and `>=`. Only the on-boundary value BV-05 distinguishes them.

## DEF-2: Ordering exactly the available stock is rejected

- **Requirement (O1):** "A new order requires … sufficient stock. *Ordering exactly the available stock is permitted.*"
- **Reproducing test:** `tests/test_orders.py::test_O2_valid_quantity_boundaries[BV-Q5]`
- **Steps:** `Bookstore({'A': 5}).place('O1', 'A', 5, 1000)`
- **Expected:** order accepted, returns `6000`, stock `A = 0`, status `PLACED`
- **Actual:** `ValueError('insufficient stock')`; stock stays `5`, no order stored
- **Cause:** the stock check rejects equality: `if quantity >= self.stock[sku]:`
- **Proposed correction:** `if quantity > self.stock[sku]:`
- **Why other tests passed:** BV-Q4 (4 < 5) and BV-Q6 (6 > 5) give the same outcome under `>=` and `>`. The starter test orders 2 of 5 and never reaches the boundary.

## DEF-3: A shipped order can be cancelled and its stock is restored

- **Requirement (O3, O4):** "*Only PLACED orders* can be shipped or cancelled … SHIPPED and CANCELLED are terminal states. Invalid transitions raise ValueError and must not change state or inventory."
- **Reproducing test:** `tests/test_orders.py::test_O4_terminal_states_reject_transitions[ST-10]`
- **Steps:** `s = Bookstore({'A': 5}); s.place('O1', 'A', 2, 1000); s.ship('O1'); s.cancel('O1')`
- **Expected:** `ValueError`; status stays `SHIPPED`; stock stays `3`
- **Actual:** no exception; status becomes `CANCELLED`; stock becomes `5` (2 shipped books are counted as available again)
- **Cause:** `cancel` only rejects the CANCELLED state: `if order['status'] == 'CANCELLED':`
- **Proposed correction:** `if order['status'] != 'PLACED':`, which mirrors the guard already used in `ship`
- **Why other tests passed:** ST-13 (cancel → cancel) is rejected by the existing guard, so "restored exactly once" holds. Only the SHIPPED → cancel path (ST-10) is unguarded. The starter suite has no lifecycle tests.

---

## Not defects (checked and passing)

Unknown order IDs raise `KeyError` (ST-3, ST-4). Invalid orders leave stock and
orders unchanged (ST-2). Discount is rounded down (BV-11, BV-13). Shipping
eligibility uses the original subtotal (BV-12). Premium shipping applies even
with express (DT-S R5).
