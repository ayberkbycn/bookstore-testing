# Mutation results: round2

Implementation: corrected (tag `corrected`). One mutant applied at a time; file restored and SHA-256 verified after every mutant.

| ID | File:line | Op | Original | Mutated | Starter | Expanded | Expanded suite: killing tests |
|---|---|---|---|---|---|---|---|
| M01 | pricing.py:2 | ROR | `if subtotal < 0:` | `if subtotal <= 0:` | survived | killed | test_P1_zero_subtotal_is_valid |
| M02 | pricing.py:4 | ROR | `subtotal >= 10000` | `subtotal > 10000` | survived | killed | test_P2_discount_threshold_boundaries[BV-05]; test_P4_order_total[BV-10] |
| M03 | pricing.py:4 | BOR | `if premium and subtotal` | `if premium or subtotal` | survived | killed | test_O2_flags_are_passed_to_pricing[premium-express]; test_P1_zero_subtotal_is_valid; test_P2_discount_threshold_boundaries[BV-04] (+8 more) |
| M04 | pricing.py:5 | CR | `return 15` | `return 10` | survived | killed | test_O2_flags_are_passed_to_pricing[premium]; test_P2_discount_threshold_boundaries[BV-05]; test_P2_discount_threshold_boundaries[BV-06] (+7 more) |
| M05 | pricing.py:8 | BOR | `if coupon:` | `if coupon or premium:` | equivalent | equivalent |  |
| M06 | pricing.py:14 | ROR | `if subtotal < 0:` | `if subtotal <= 0:` | survived | killed | test_P1_zero_subtotal_is_valid |
| M07 | pricing.py:16 | ROR | `subtotal >= 15000` | `subtotal > 15000` | survived | killed | test_O2_flags_are_passed_to_pricing[premium]; test_P3_shipping_threshold_boundaries[BV-08]; test_P3_shipping_threshold_boundaries[BV-08-premium] (+3 more) |
| M08 | pricing.py:16 | CR | `subtotal >= 15000` | `subtotal >= 10000` | survived | killed | test_P3_shipping_threshold_boundaries[BV-07]; test_P3_shipping_threshold_boundaries[BV-07-premium]; test_P3_shipping_threshold_boundaries[BV-07-express] (+2 more) |
| M09 | pricing.py:18 | BOR | `if premium:` | `if not premium:` | killed | killed | test_O2_valid_quantity_boundaries[BV-Q3]; test_O2_valid_quantity_boundaries[BV-Q4]; test_O2_valid_quantity_boundaries[BV-Q5] (+22 more) |
| M10 | pricing.py:21 | CR | `return 1500` | `return 1000` | survived | killed | test_O2_flags_are_passed_to_pricing[coupon-express]; test_O2_flags_are_passed_to_pricing[express]; test_P3_shipping_threshold_boundaries[BV-07-express] (+3 more) |
| M11 | pricing.py:26 | AOR | `// 100` | `/ 100` | survived | killed | test_P4_order_total[BV-11]; test_P4_order_total[BV-13]; test_P4_order_total[EP-R2-a] (+2 more) |
| M12 | pricing.py:27 | AOR | `subtotal - discount` | `subtotal + discount` | survived | killed | test_O2_flags_are_passed_to_pricing[premium]; test_O2_flags_are_passed_to_pricing[coupon-express]; test_O2_flags_are_passed_to_pricing[premium-express] (+9 more) |
| M13 | orders.py:12 | ROR | `quantity <= 0` | `quantity < 0` | survived | killed | test_O1_invalid_order_raises_and_changes_nothing[BV-Q2] |
| M14 | orders.py:12 | BOR | `or unit_price <= 0` | `and unit_price <= 0` | survived | killed | test_O1_invalid_order_raises_and_changes_nothing[BV-Q2]; test_O1_invalid_order_raises_and_changes_nothing[BV-U1] |
| M15 | orders.py:14 | ROR | `if quantity > self.stock[sku]:` | `if quantity >= self.stock[sku]:` | survived | killed | test_O3_cancel_restores_exactly_the_ordered_quantity[MUT-M20-A5]; test_O2_valid_quantity_boundaries[BV-Q5] |
| M16 | orders.py:17 | AOR | `self.stock[sku] -= quantity` | `self.stock[sku] += quantity` | killed | killed | test_O2_stock_decreases_only_for_the_ordered_sku[MUT-M17-A3]; test_O2_stock_decreases_only_for_the_ordered_sku[MUT-M17-C7]; test_O3_cancel_restores_exactly_the_ordered_quantity[MUT-M20-A1] (+15 more) |
| M17 | orders.py:17 | CR | `self.stock[sku] -= quantity` | `self.stock['A'] -= quantity` | survived | killed | test_O2_stock_decreases_only_for_the_ordered_sku[MUT-M17-C7]; test_O3_cancel_restores_exactly_the_ordered_quantity[MUT-M20-C7] |
| M18 | orders.py:24 | ROR | `if order['status'] != 'PLACED':` | `if order['status'] == 'PLACED':` | survived | killed | test_O3_ship_placed_order; test_O4_terminal_states_reject_transitions[ST-9]; test_O4_terminal_states_reject_transitions[ST-10] (+2 more) |
| M19 | orders.py:30 | ROR | `if order['status'] != 'PLACED':` | `if order['status'] == 'PLACED':` | survived | killed | test_O3_cancel_restores_exactly_the_ordered_quantity[MUT-M20-A1]; test_O3_cancel_restores_exactly_the_ordered_quantity[MUT-M20-A5]; test_O3_cancel_restores_exactly_the_ordered_quantity[MUT-M20-C7] (+6 more) |
| M20 | orders.py:32 | CR | `+= order['quantity']` | `+= 2` | survived | killed | test_O3_cancel_restores_exactly_the_ordered_quantity[MUT-M20-A1]; test_O3_cancel_restores_exactly_the_ordered_quantity[MUT-M20-A5]; test_O3_cancel_restores_exactly_the_ordered_quantity[MUT-M20-C7] |

Starter-suite killing tests:

- M09: test_standard_shipping
- M16: test_order_reduces_stock

| Suite | Killed | Survived (non-equiv.) | Equivalent | Invalid | Timeout | Mutation score |
|---|---|---|---|---|---|---|
| starter | 2 | 17 | 1 | 0 | 0 | 2/(2+17) = **10.5%** |
| expanded | 19 | 0 | 1 | 0 | 0 | 19/(19+0) = **100.0%** |

Equivalent mutants (justified):

- M05: Line 8 is reached only when line 6 `if premium:` was False, so `premium` is always False there and `coupon or premium` == `coupon` for every input. No test can distinguish it.
