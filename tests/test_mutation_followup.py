"""Follow-up tests added after mutation round 1.

Round 1 left two non-equivalent mutants alive in the expanded suite:
  M17  orders.py:17  self.stock[sku] -= quantity  ->  self.stock['A'] -= quantity
  M20  orders.py:32  += order['quantity']           ->  += 2
Both survived because of monotonous test data, not missing requirements:
every stock assertion used SKU 'A', and every cancellation used quantity 2.
These tests vary the SKU and the quantity and compare the whole inventory.
"""
import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    """Fresh store for every test."""
    return Bookstore({"A": 5, "B": 0, "C": 100})


@pytest.mark.parametrize("sku, quantity", [("A", 3), ("C", 7)],
                         ids=["MUT-M17-A3", "MUT-M17-C7"])
def test_O2_stock_decreases_only_for_the_ordered_sku(shop, sku, quantity):
    """REQ O2 | MUT-M17: the ordered SKU decreases by its quantity, others unchanged."""
    expected = dict(shop.stock)
    expected[sku] -= quantity
    shop.place("O1", sku, quantity, 100)
    assert shop.stock == expected


@pytest.mark.parametrize("sku, quantity", [("A", 1), ("A", 5), ("C", 7)],
                         ids=["MUT-M20-A1", "MUT-M20-A5", "MUT-M20-C7"])
def test_O3_cancel_restores_exactly_the_ordered_quantity(shop, sku, quantity):
    """REQ O3 | MUT-M20: cancellation restores exactly the reserved quantity."""
    before = dict(shop.stock)
    shop.place("O1", sku, quantity, 100)
    shop.cancel("O1")
    assert shop.stock == before
