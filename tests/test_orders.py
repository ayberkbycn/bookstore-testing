"""Inventory and order-lifecycle tests derived from equivalence partitioning,
boundary value analysis and the state-transition table.

The oracle is Section 4 "Inventory and order lifecycle" of the project brief.
Every test builds its own Bookstore through the `shop` fixture, so no state
is shared between tests.

Requirement IDs used for traceability:
  O1  A new order needs a unique ID, an existing SKU, a positive quantity,
      a positive unit price and sufficient stock (ordering exactly the
      available stock is allowed). Invalid orders raise ValueError and do
      not change inventory or orders.
  O2  A successful order decreases stock by its quantity, stores its
      calculated total and enters PLACED status.
  O3  Only PLACED orders can be shipped or cancelled. Shipping -> SHIPPED,
      stock unchanged. Cancelling -> CANCELLED, stock restored exactly once.
  O4  SHIPPED and CANCELLED are terminal. Invalid transitions raise
      ValueError and change neither state nor inventory. Shipping or
      cancelling an unknown order ID raises KeyError.

Design IDs (EP-*, BV-*, ST-*, SEQ-*) refer to the tables in the report.
"""
import copy

import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    """Fresh store for every test: A has 5 units, B is out of stock."""
    return Bookstore({"A": 5, "B": 0, "C": 100})


def snapshot(store):
    """Deep copy of everything an invalid operation must leave unchanged."""
    return copy.deepcopy(store.stock), copy.deepcopy(store.orders)


def place_default(store, order_id="O1", quantity=2):
    """Place a valid order of `quantity` x 1000 cents of SKU A."""
    return store.place(order_id, "A", quantity, 1000)


# --------------------------------------------------------------------------
# O1 - invalid orders are rejected without side effects
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    "sku, quantity, unit_price",
    [
        ("Z", 1, 1000),   # EP-K2 unknown SKU
        ("A", 0, 1000),   # BV-Q2 zero quantity
        ("A", -1, 1000),  # BV-Q1 negative quantity
        ("A", 6, 1000),   # BV-Q6 stock + 1
        ("A", 1, 0),      # BV-U1 zero price
        ("A", 1, -1),     # EP-U1 negative price
        ("B", 1, 1000),   # BV-T1 initial stock 0
    ],
    ids=["EP-K2", "BV-Q2", "BV-Q1", "BV-Q6", "BV-U1", "EP-U1", "BV-T1"],
)
def test_O1_invalid_order_raises_and_changes_nothing(shop, sku, quantity,
                                                     unit_price):
    """REQ O1 | ST-2: invalid input -> ValueError, stock and orders intact."""
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place("O1", sku, quantity, unit_price)
    assert snapshot(shop) == before


def test_O1_duplicate_order_id_rejected(shop):
    """REQ O1 | EP-O2, ST-5: a second order with the same ID is rejected."""
    place_default(shop, "O1", 2)
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place("O1", "C", 1, 1000)
    assert snapshot(shop) == before


# --------------------------------------------------------------------------
# O1 / O2 - valid quantity and price boundaries (stock A = 5)
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    "quantity, expected_stock, expected_total",
    [
        (1, 4, 2000),   # BV-Q3 minimum valid quantity: 1000 + 1000 shipping
        (4, 1, 5000),   # BV-Q4 stock - 1
        (5, 0, 6000),   # BV-Q5 exactly the available stock
    ],
    ids=["BV-Q3", "BV-Q4", "BV-Q5"],
)
def test_O2_valid_quantity_boundaries(shop, quantity, expected_stock,
                                      expected_total):
    """REQ O1, O2 | EP-Q2, BV-Q3..Q5: stock decreases, total stored, PLACED."""
    total = shop.place("O1", "A", quantity, 1000)
    assert total == expected_total
    assert shop.stock["A"] == expected_stock
    assert shop.orders["O1"]["status"] == "PLACED"
    assert shop.orders["O1"]["total"] == expected_total
    assert shop.orders["O1"]["quantity"] == quantity


def test_O2_minimum_unit_price_is_valid(shop):
    """REQ O1, O2 | BV-U2: unit price 1 is accepted."""
    assert shop.place("O1", "A", 1, 1) == 1001
    assert shop.stock["A"] == 4


def test_O2_other_skus_unchanged(shop):
    """REQ O2: only the ordered SKU's stock decreases."""
    place_default(shop)
    assert shop.stock == {"A": 3, "B": 0, "C": 100}


@pytest.mark.parametrize(
    "kwargs, quantity, unit_price, expected_total",
    [
        ({"premium": True}, 10, 1500, 12750),          # 15000 premium
        ({"coupon": True, "express": True}, 1, 5000, 6250),
        ({"express": True}, 1, 5000, 6500),
        ({"premium": True, "express": True}, 1, 5000, 5000),  # 4500 + 500
    ],
    ids=["premium", "coupon-express", "express", "premium-express"],
)
def test_O2_flags_are_passed_to_pricing(shop, kwargs, quantity, unit_price,
                                        expected_total):
    """REQ O2, P2, P3, P4: the stored total uses the customer's flags."""
    total = shop.place("O1", "C", quantity, unit_price, **kwargs)
    assert total == expected_total
    assert shop.orders["O1"]["total"] == expected_total


# --------------------------------------------------------------------------
# O3 - valid transitions (ST-1, ST-6, ST-7)
# --------------------------------------------------------------------------
def test_O3_ship_placed_order(shop):
    """REQ O3 | ST-6, SEQ-1: PLACED -> SHIPPED, stock unchanged."""
    place_default(shop)
    shop.ship("O1")
    assert shop.orders["O1"]["status"] == "SHIPPED"
    assert shop.stock["A"] == 3


def test_O3_cancel_placed_order_restores_stock(shop):
    """REQ O3 | ST-7, SEQ-2: PLACED -> CANCELLED, stock restored."""
    place_default(shop)
    shop.cancel("O1")
    assert shop.orders["O1"]["status"] == "CANCELLED"
    assert shop.stock["A"] == 5


def test_O3_cancel_affects_only_its_own_order(shop):
    """REQ O3: cancelling one order leaves other orders and stock alone."""
    place_default(shop, "O1", 2)
    place_default(shop, "O2", 1)
    shop.cancel("O1")
    assert shop.orders["O2"]["status"] == "PLACED"
    assert shop.stock["A"] == 4


# --------------------------------------------------------------------------
# O4 - invalid transitions from terminal states (ST-9, ST-10, ST-12, ST-13)
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    "first, second, expected_status, expected_stock",
    [
        ("ship", "ship", "SHIPPED", 3),          # ST-9,  SEQ-6
        ("ship", "cancel", "SHIPPED", 3),        # ST-10, SEQ-4
        ("cancel", "ship", "CANCELLED", 5),      # ST-12, SEQ-5
        ("cancel", "cancel", "CANCELLED", 5),    # ST-13, SEQ-3
    ],
    ids=["ST-9", "ST-10", "ST-12", "ST-13"],
)
def test_O4_terminal_states_reject_transitions(shop, first, second,
                                               expected_status,
                                               expected_stock):
    """REQ O3, O4: terminal state -> ValueError, state and stock unchanged."""
    place_default(shop)
    getattr(shop, first)("O1")
    before = snapshot(shop)
    with pytest.raises(ValueError):
        getattr(shop, second)("O1")
    assert shop.orders["O1"]["status"] == expected_status
    assert shop.stock["A"] == expected_stock
    assert snapshot(shop) == before


@pytest.mark.parametrize("terminal", ["ship", "cancel"],
                         ids=["ST-8", "ST-11"])
def test_O4_duplicate_id_rejected_in_terminal_state(shop, terminal):
    """REQ O1, O4 | ST-8, ST-11: a used ID stays used after ship/cancel."""
    place_default(shop)
    getattr(shop, terminal)("O1")
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place("O1", "C", 1, 1000)
    assert snapshot(shop) == before


# --------------------------------------------------------------------------
# O4 - unknown order IDs (ST-3, ST-4)
# --------------------------------------------------------------------------
@pytest.mark.parametrize("action", ["ship", "cancel"], ids=["ST-3", "ST-4"])
def test_O4_unknown_order_id_raises_keyerror(shop, action):
    """REQ O4 | ST-3, ST-4: unknown ID -> KeyError, nothing changes."""
    place_default(shop)
    before = snapshot(shop)
    with pytest.raises(KeyError):
        getattr(shop, action)("NOPE")
    assert snapshot(shop) == before
