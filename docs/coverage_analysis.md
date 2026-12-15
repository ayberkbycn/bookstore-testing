# Coverage measurement and interpretation

Command (one line, from `bookstore_project`):

    python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml

Statement and branch coverage are calculated **separately** from the counts in
`coverage.xml` (`lines-covered/lines-valid`, `branches-covered/branches-valid`).
The terminal "Cover" column is a combined figure, (statements hit + branch
outcomes hit) / (statements + branch outcomes), and is neither metric.
"BrPart" is the number of *partially* covered decisions, not the number of
missed branch outcomes.

## 1. Results

| Suite | Implementation | Tests | Statements | Statement cov. | Branch outcomes | Branch cov. | "Cover" column | Evidence |
|---|---|---|---|---|---|---|---|---|
| Starter | original (`baseline`) | 2 | 30 / 50 | **60.0%** | 11 / 26 | **42.3%** | 54% | `02_baseline_coverage.txt` |
| Starter | corrected (`corrected`) | 2 | 30 / 50 | **60.0%** | 11 / 26 | **42.3%** | 54% | `11_coverage_starter_on_corrected.txt` |
| Expanded | original (`baseline`) | 85 | 50 / 50 | **100%** | 26 / 26 | **100%** | 100% | `05_coverage_expanded_on_original.xml` |
| Expanded | corrected (`corrected`) | 85 | 50 / 50 | **100%** | 26 / 26 | **100%** | 100% | `09_coverage_corrected.xml` |

Check of the combined column for the starter suite: (30 + 11) / (50 + 26) = 41 / 76 = 53.9% ≈ 54%.

The fixes did not change the number of statements (50) or branch outcomes (26),
so before/after figures are directly comparable.

## 2. What the starter suite missed and which tests now cover it

Missed statements (starter suite): `orders.py` 11, 13, 15, 23–26, 29–33;
`pricing.py` 3, 5, 7, 9, 15, 17, 19, 21 (20 statements).

Missed branch outcomes (15 of 26), given as source line → target line:

| # | File | Arc | Meaning | Targeted tests that now cover it |
|---|---|---|---|---|
| 1 | pricing.py | 2→3 | `discount_rate` negative subtotal | `test_P1_negative_subtotal_raises[rate-*]` |
| 2 | pricing.py | 4→5 | premium, subtotal ≥ 10 000 → 15 | BV-05, BV-06, DT-D-R1, DT-D-R2 |
| 3 | pricing.py | 6→7 | premium below threshold → 10 | BV-04, DT-D-R5, DT-D-R6 |
| 4 | pricing.py | 8→9 | non-premium with coupon → 5 | DT-D-R3, DT-D-R7, BV-04-coupon |
| 5 | pricing.py | 14→15 | `shipping_fee` negative subtotal | `test_P1_negative_subtotal_raises[ship-*]` |
| 6 | pricing.py | 16→17 | subtotal ≥ 15 000 → free | BV-08, BV-09, DT-S-R1..R4 |
| 7 | pricing.py | 18→19 | premium below threshold → 500 | DT-S-R5, DT-S-R6, BV-07-premium |
| 8 | pricing.py | 20→21 | non-premium express → 1 500 | DT-S-R7, BV-07-express |
| 9 | orders.py | 10→11 | duplicate order ID | `test_O1_duplicate_order_id_rejected`, ST-8, ST-11 |
| 10 | orders.py | 12→13 | unknown SKU / quantity ≤ 0 / price ≤ 0 | EP-K2, BV-Q1, BV-Q2, BV-U1, EP-U1 |
| 11 | orders.py | 14→15 | insufficient stock | BV-Q6, BV-T1 |
| 12 | orders.py | 24→25 | ship a non-PLACED order | ST-9, ST-12 |
| 13 | orders.py | 24→26 | ship a PLACED order | `test_O3_ship_placed_order` |
| 14 | orders.py | 30→31 | cancel rejected | ST-13 (and ST-10 after DEF-3) |
| 15 | orders.py | 30→32 | cancel a PLACED order | `test_O3_cancel_placed_order_restores_stock` |

Lines in `ship` and `cancel` (23–26, 29–33) were never executed by the starter
suite because it contains no lifecycle test at all.

## 3. Remaining gaps

There are no remaining uncovered statements or branch outcomes. Known limits of
what these metrics measure:

- **Compound conditions.** Line 12 (`sku not in stock or quantity <= 0 or unit_price <= 0`)
  counts as one decision with two outcomes. Branch coverage is satisfied by any
  single invalid input; it does not require each sub-condition to be exercised.
  The suite covers each sub-condition separately (EP-K2, BV-Q1/BV-Q2, BV-U1/EP-U1),
  but coverage.py does not report this (no condition / MC/DC coverage).
- **Boundary values are not measured.** Coverage records *which* lines and
  arcs ran, not *with which values*. A test with subtotal 10 001 and a test with
  10 000 produce identical coverage for line 4.
- **Out-of-scope inputs** (non-integer types, `None`) are excluded by the
  requirements and are not tested.

## 4. High coverage did not guarantee fault detection

Running the expanded suite on the **original** implementation with only the
boundary tests that expose the defects deselected:

    python -m pytest --cov=bookstore --cov-branch -k "not BV-05 and not BV-10 and not BV-Q5 and not ST-10"

gives **79 passed, 0 failed, 100% statement and 100% branch coverage**, while
all three defects are still present (`12_coverage_100pct_misses_defects.txt`).
DEF-1 and DEF-2 are off-by-one relational errors (`>` vs `>=`): every arc of
the faulty decision can be executed with values on either side of the
boundary without ever using the boundary itself. DEF-3 is a missing case in a
guard: both outcomes of `== 'CANCELLED'` are reachable without trying the
SHIPPED → cancel transition. Only tests derived from BVA and the
state-transition table exposed them.
