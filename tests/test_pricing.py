"""Pricing tests derived from equivalence partitioning (EP), boundary value
analysis (BVA) and decision tables (DT).

The oracle is Section 4 "Pricing" of the project brief, never the code.
Monetary values are integer cents.

Requirement IDs used for traceability:
  P1  Negative subtotal raises ValueError; zero is a valid subtotal.
  P2  Discount: premium 15% if subtotal >= 10 000 else 10%; non-premium 5%
      with coupon else 0%; premium and coupon do not stack.
  P3  Shipping: free if subtotal >= 15 000; otherwise premium 500,
      non-premium express 1 500, other 1 000.
  P4  Total = subtotal - floor(discount) + shipping; shipping eligibility
      uses the original subtotal.

Design IDs (EP-*, BV-*, DT-*) refer to the tables in the report.
"""
import pytest

from bookstore.pricing import discount_rate, shipping_fee, order_total

T, F = True, False


# --------------------------------------------------------------------------
# P1 - negative and zero subtotals (EP-S1, BV-01, BV-02)
# --------------------------------------------------------------------------
@pytest.mark.parametrize("subtotal", [-1, -5000], ids=["BV-01", "EP-S1"])
@pytest.mark.parametrize(
    "call",
    [
        lambda s: discount_rate(s, F, F),
        lambda s: discount_rate(s, T, T),
        lambda s: shipping_fee(s, F, F),
        lambda s: shipping_fee(s, T, T),
        lambda s: order_total(s, F, F, F),
        lambda s: order_total(s, T, T, T),
    ],
    ids=["rate-none", "rate-all", "ship-none", "ship-all",
         "total-none", "total-all"],
)
def test_P1_negative_subtotal_raises(call, subtotal):
    """REQ P1 | EP-S1, BV-01: any negative subtotal is rejected."""
    with pytest.raises(ValueError):
        call(subtotal)


def test_P1_zero_subtotal_is_valid():
    """REQ P1, P2, P3, P4 | BV-02: zero is a valid subtotal."""
    assert discount_rate(0, F, F) == 0
    assert discount_rate(0, T, F) == 10
    assert discount_rate(0, F, T) == 5
    assert shipping_fee(0, F, F) == 1000
    assert order_total(0, F, F, F) == 1000


# --------------------------------------------------------------------------
# P2 - discount boundary values around 10 000 (BV-04 .. BV-06)
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    "subtotal, premium, coupon, expected",
    [
        (9999, T, F, 10),    # BV-04 just below threshold
        (10000, T, F, 15),   # BV-05 on threshold ("at least")
        (10001, T, F, 15),   # BV-06 just above threshold
        (9999, F, T, 5),     # threshold must not affect non-premium
        (10000, F, T, 5),
        (10000, F, F, 0),
    ],
    ids=["BV-04", "BV-05", "BV-06", "BV-04-coupon", "BV-05-coupon",
         "BV-05-none"],
)
def test_P2_discount_threshold_boundaries(subtotal, premium, coupon, expected):
    """REQ P2 | BV-04..BV-06: 10 000 is inclusive for premium 15%."""
    assert discount_rate(subtotal, premium, coupon) == expected


# --------------------------------------------------------------------------
# P2 - full discount decision table (DT-D R1..R8)
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    "subtotal, premium, coupon, expected",
    [
        (12000, T, T, 15),  # R1 -> D1
        (12000, T, F, 15),  # R2 -> D1
        (12000, F, T, 5),   # R3 -> D3
        (12000, F, F, 0),   # R4 -> D4
        (5000, T, T, 10),   # R5 -> D2
        (5000, T, F, 10),   # R6 -> D2
        (5000, F, T, 5),    # R7 -> D3
        (5000, F, F, 0),    # R8 -> D4
    ],
    ids=[f"DT-D-R{i}" for i in range(1, 9)],
)
def test_P2_discount_decision_table(subtotal, premium, coupon, expected):
    """REQ P2 | DT-D R1..R8: every rule of the full discount table."""
    assert discount_rate(subtotal, premium, coupon) == expected


def test_P2_premium_and_coupon_do_not_stack():
    """REQ P2 | DT-D R1, R5: coupon adds nothing for premium customers."""
    assert discount_rate(5000, T, T) == discount_rate(5000, T, F) == 10
    assert discount_rate(12000, T, T) == discount_rate(12000, T, F) == 15


# --------------------------------------------------------------------------
# P3 - shipping boundary values around 15 000 (BV-03, BV-07 .. BV-09)
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    "subtotal, premium, express, expected",
    [
        (1, F, F, 1000),       # BV-03
        (14999, F, F, 1000),   # BV-07
        (15000, F, F, 0),      # BV-08 on threshold ("at least")
        (15001, F, F, 0),      # BV-09
        (14999, T, F, 500),
        (15000, T, F, 0),
        (14999, F, T, 1500),
        (15000, F, T, 0),
    ],
    ids=["BV-03", "BV-07", "BV-08", "BV-09", "BV-07-premium",
         "BV-08-premium", "BV-07-express", "BV-08-express"],
)
def test_P3_shipping_threshold_boundaries(subtotal, premium, express, expected):
    """REQ P3 | BV-03, BV-07..BV-09: 15 000 is inclusive for free shipping."""
    assert shipping_fee(subtotal, premium, express) == expected


# --------------------------------------------------------------------------
# P3 - full shipping decision table (DT-S R1..R8)
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    "subtotal, premium, express, expected",
    [
        (20000, T, T, 0),     # R1 -> S1
        (20000, T, F, 0),     # R2 -> S1
        (20000, F, T, 0),     # R3 -> S1
        (20000, F, F, 0),     # R4 -> S1
        (5000, T, T, 500),    # R5 -> S2 (premium wins over express)
        (5000, T, F, 500),    # R6 -> S2
        (5000, F, T, 1500),   # R7 -> S3
        (5000, F, F, 1000),   # R8 -> S4
    ],
    ids=[f"DT-S-R{i}" for i in range(1, 9)],
)
def test_P3_shipping_decision_table(subtotal, premium, express, expected):
    """REQ P3 | DT-S R1..R8: every rule of the full shipping table."""
    assert shipping_fee(subtotal, premium, express) == expected


# --------------------------------------------------------------------------
# P4 - order total, rounding and original-subtotal eligibility
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    "subtotal, premium, coupon, express, expected",
    [
        (10000, T, F, F, 9000),    # BV-10: 10000 - 1500 + 500
        (14999, T, F, F, 13250),   # BV-11: floor(2249.85)=2249
        (15000, T, F, F, 12750),   # BV-12: free shipping by original subtotal
        (9999, F, T, F, 10500),    # BV-13: floor(499.95)=499
        (999, F, T, F, 1950),      # EP-R2: floor(49.95)=49
        (1, F, T, F, 1001),        # EP-R2: floor(0.05)=0
        (5000, F, F, T, 6500),     # express fee added
        (5000, F, T, T, 6250),     # 5000 - 250 + 1500
        (20000, T, T, T, 17000),   # 20000 - 3000 + 0
        (15000, F, T, F, 14250),   # 15000 - 750 = 14250 < 15000, still free
    ],
    ids=["BV-10", "BV-11", "BV-12", "BV-13", "EP-R2-a", "EP-R2-b",
         "EP-express", "EP-coupon-express", "EP-all-flags",
         "EP-original-subtotal"],
)
def test_P4_order_total(subtotal, premium, coupon, express, expected):
    """REQ P4 | BV-10..BV-13, EP-R1/R2: total, floor rounding, eligibility."""
    assert order_total(subtotal, premium, coupon, express) == expected


def test_P4_discount_is_rounded_down_not_to_nearest():
    """REQ P4 | EP-R2: 499.95 must become 499, not 500."""
    # nearest rounding would give 9999 - 500 + 1000 = 10499
    assert order_total(9999, F, T, F) == 10500
