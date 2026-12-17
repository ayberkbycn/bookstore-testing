"""Order-dependent (flaky) test demonstration - BEFORE repair.

Not part of the project test suite: the file name does not match pytest's
test_*.py pattern, so `python -m pytest` and CI never collect it. It is run
only through flaky_demo/run_demo.py.

Cause of flakiness: all tests share ONE module-level Bookstore. A test that
places an order changes the stock that other tests assume is fresh, so the
outcome depends on the order in which the tests run.
"""
import pytest

from bookstore.orders import Bookstore

STORE = Bookstore({"A": 5})          # shared mutable state


def test_initial_stock_is_five():
    assert STORE.stock["A"] == 5


def test_place_order_reduces_stock():
    STORE.place("O1", "A", 2, 1000)
    assert STORE.stock["A"] == 3


def test_unknown_order_cannot_be_shipped():
    with pytest.raises(KeyError):
        STORE.ship("NOPE")
