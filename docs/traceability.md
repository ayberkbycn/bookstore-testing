# Traceability matrix

Generated from `pytest --collect-only`; requirement IDs come from each test docstring.

| # | File | Test | Design ID | Requirement(s) |
|---|---|---|---|---|
| 1 | test_orders.py | `test_O1_invalid_order_raises_and_changes_nothing` | EP-K2 | O1 |
| 2 | test_orders.py | `test_O1_invalid_order_raises_and_changes_nothing` | BV-Q2 | O1 |
| 3 | test_orders.py | `test_O1_invalid_order_raises_and_changes_nothing` | BV-Q1 | O1 |
| 4 | test_orders.py | `test_O1_invalid_order_raises_and_changes_nothing` | BV-Q6 | O1 |
| 5 | test_orders.py | `test_O1_invalid_order_raises_and_changes_nothing` | BV-U1 | O1 |
| 6 | test_orders.py | `test_O1_invalid_order_raises_and_changes_nothing` | EP-U1 | O1 |
| 7 | test_orders.py | `test_O1_invalid_order_raises_and_changes_nothing` | BV-T1 | O1 |
| 8 | test_orders.py | `test_O1_duplicate_order_id_rejected` | EP-O2, ST-5 | O1 |
| 9 | test_orders.py | `test_O2_valid_quantity_boundaries` | BV-Q3 | O1, O2 |
| 10 | test_orders.py | `test_O2_valid_quantity_boundaries` | BV-Q4 | O1, O2 |
| 11 | test_orders.py | `test_O2_valid_quantity_boundaries` | BV-Q5 | O1, O2 |
| 12 | test_orders.py | `test_O2_minimum_unit_price_is_valid` | BV-U2 | O1, O2 |
| 13 | test_orders.py | `test_O2_other_skus_unchanged` |  | O2 |
| 14 | test_orders.py | `test_O2_flags_are_passed_to_pricing` | premium | O2, P2, P3, P4 |
| 15 | test_orders.py | `test_O2_flags_are_passed_to_pricing` | coupon-express | O2, P2, P3, P4 |
| 16 | test_orders.py | `test_O2_flags_are_passed_to_pricing` | express | O2, P2, P3, P4 |
| 17 | test_orders.py | `test_O2_flags_are_passed_to_pricing` | premium-express | O2, P2, P3, P4 |
| 18 | test_orders.py | `test_O3_ship_placed_order` | ST-6, SEQ-1 | O3 |
| 19 | test_orders.py | `test_O3_cancel_placed_order_restores_stock` | ST-7, SEQ-2 | O3 |
| 20 | test_orders.py | `test_O3_cancel_affects_only_its_own_order` |  | O3 |
| 21 | test_orders.py | `test_O4_terminal_states_reject_transitions` | ST-9 | O3, O4 |
| 22 | test_orders.py | `test_O4_terminal_states_reject_transitions` | ST-10 | O3, O4 |
| 23 | test_orders.py | `test_O4_terminal_states_reject_transitions` | ST-12 | O3, O4 |
| 24 | test_orders.py | `test_O4_terminal_states_reject_transitions` | ST-13 | O3, O4 |
| 25 | test_orders.py | `test_O4_duplicate_id_rejected_in_terminal_state` | ST-8 | O1, O4 |
| 26 | test_orders.py | `test_O4_duplicate_id_rejected_in_terminal_state` | ST-11 | O1, O4 |
| 27 | test_orders.py | `test_O4_unknown_order_id_raises_keyerror` | ST-3 | O4 |
| 28 | test_orders.py | `test_O4_unknown_order_id_raises_keyerror` | ST-4 | O4 |
| 29 | test_pricing.py | `test_P1_negative_subtotal_raises` | rate-none-BV-01 | P1 |
| 30 | test_pricing.py | `test_P1_negative_subtotal_raises` | rate-none-EP-S1 | P1 |
| 31 | test_pricing.py | `test_P1_negative_subtotal_raises` | rate-all-BV-01 | P1 |
| 32 | test_pricing.py | `test_P1_negative_subtotal_raises` | rate-all-EP-S1 | P1 |
| 33 | test_pricing.py | `test_P1_negative_subtotal_raises` | ship-none-BV-01 | P1 |
| 34 | test_pricing.py | `test_P1_negative_subtotal_raises` | ship-none-EP-S1 | P1 |
| 35 | test_pricing.py | `test_P1_negative_subtotal_raises` | ship-all-BV-01 | P1 |
| 36 | test_pricing.py | `test_P1_negative_subtotal_raises` | ship-all-EP-S1 | P1 |
| 37 | test_pricing.py | `test_P1_negative_subtotal_raises` | total-none-BV-01 | P1 |
| 38 | test_pricing.py | `test_P1_negative_subtotal_raises` | total-none-EP-S1 | P1 |
| 39 | test_pricing.py | `test_P1_negative_subtotal_raises` | total-all-BV-01 | P1 |
| 40 | test_pricing.py | `test_P1_negative_subtotal_raises` | total-all-EP-S1 | P1 |
| 41 | test_pricing.py | `test_P1_zero_subtotal_is_valid` | BV-02 | P1, P2, P3, P4 |
| 42 | test_pricing.py | `test_P2_discount_threshold_boundaries` | BV-04 | P2 |
| 43 | test_pricing.py | `test_P2_discount_threshold_boundaries` | BV-05 | P2 |
| 44 | test_pricing.py | `test_P2_discount_threshold_boundaries` | BV-06 | P2 |
| 45 | test_pricing.py | `test_P2_discount_threshold_boundaries` | BV-04-coupon | P2 |
| 46 | test_pricing.py | `test_P2_discount_threshold_boundaries` | BV-05-coupon | P2 |
| 47 | test_pricing.py | `test_P2_discount_threshold_boundaries` | BV-05-none | P2 |
| 48 | test_pricing.py | `test_P2_discount_decision_table` | DT-D-R1 | P2 |
| 49 | test_pricing.py | `test_P2_discount_decision_table` | DT-D-R2 | P2 |
| 50 | test_pricing.py | `test_P2_discount_decision_table` | DT-D-R3 | P2 |
| 51 | test_pricing.py | `test_P2_discount_decision_table` | DT-D-R4 | P2 |
| 52 | test_pricing.py | `test_P2_discount_decision_table` | DT-D-R5 | P2 |
| 53 | test_pricing.py | `test_P2_discount_decision_table` | DT-D-R6 | P2 |
| 54 | test_pricing.py | `test_P2_discount_decision_table` | DT-D-R7 | P2 |
| 55 | test_pricing.py | `test_P2_discount_decision_table` | DT-D-R8 | P2 |
| 56 | test_pricing.py | `test_P2_premium_and_coupon_do_not_stack` | DT-D R1, R5 | P2 |
| 57 | test_pricing.py | `test_P3_shipping_threshold_boundaries` | BV-03 | P3 |
| 58 | test_pricing.py | `test_P3_shipping_threshold_boundaries` | BV-07 | P3 |
| 59 | test_pricing.py | `test_P3_shipping_threshold_boundaries` | BV-08 | P3 |
| 60 | test_pricing.py | `test_P3_shipping_threshold_boundaries` | BV-09 | P3 |
| 61 | test_pricing.py | `test_P3_shipping_threshold_boundaries` | BV-07-premium | P3 |
| 62 | test_pricing.py | `test_P3_shipping_threshold_boundaries` | BV-08-premium | P3 |
| 63 | test_pricing.py | `test_P3_shipping_threshold_boundaries` | BV-07-express | P3 |
| 64 | test_pricing.py | `test_P3_shipping_threshold_boundaries` | BV-08-express | P3 |
| 65 | test_pricing.py | `test_P3_shipping_decision_table` | DT-S-R1 | P3 |
| 66 | test_pricing.py | `test_P3_shipping_decision_table` | DT-S-R2 | P3 |
| 67 | test_pricing.py | `test_P3_shipping_decision_table` | DT-S-R3 | P3 |
| 68 | test_pricing.py | `test_P3_shipping_decision_table` | DT-S-R4 | P3 |
| 69 | test_pricing.py | `test_P3_shipping_decision_table` | DT-S-R5 | P3 |
| 70 | test_pricing.py | `test_P3_shipping_decision_table` | DT-S-R6 | P3 |
| 71 | test_pricing.py | `test_P3_shipping_decision_table` | DT-S-R7 | P3 |
| 72 | test_pricing.py | `test_P3_shipping_decision_table` | DT-S-R8 | P3 |
| 73 | test_pricing.py | `test_P4_order_total` | BV-10 | P4 |
| 74 | test_pricing.py | `test_P4_order_total` | BV-11 | P4 |
| 75 | test_pricing.py | `test_P4_order_total` | BV-12 | P4 |
| 76 | test_pricing.py | `test_P4_order_total` | BV-13 | P4 |
| 77 | test_pricing.py | `test_P4_order_total` | EP-R2-a | P4 |
| 78 | test_pricing.py | `test_P4_order_total` | EP-R2-b | P4 |
| 79 | test_pricing.py | `test_P4_order_total` | EP-express | P4 |
| 80 | test_pricing.py | `test_P4_order_total` | EP-coupon-express | P4 |
| 81 | test_pricing.py | `test_P4_order_total` | EP-all-flags | P4 |
| 82 | test_pricing.py | `test_P4_order_total` | EP-original-subtotal | P4 |
| 83 | test_pricing.py | `test_P4_discount_is_rounded_down_not_to_nearest` | EP-R2 | P4 |
| 84 | test_starter.py | `test_standard_shipping` | DT-S-R8 | P3 |
| 85 | test_starter.py | `test_order_reduces_stock` | EP-Q2 | O2 |

## Test cases per requirement

| Requirement | Test cases |
|---|---|
| O1 | 14 |
| O2 | 10 |
| O3 | 7 |
| O4 | 8 |
| P1 | 13 |
| P2 | 20 |
| P3 | 22 |
| P4 | 16 |
