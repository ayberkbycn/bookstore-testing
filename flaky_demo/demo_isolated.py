"""Order-dependent (flaky) test demonstration - AFTER repair.

Repair: the shared module-level Bookstore was replaced by a pytest fixture
that builds a fresh Bookstore for every test (test isolation). No test can
observe another test's orders any more, so the run order no longer matters.
Assertions are unchanged; nothing was weakened, skipped or retried.
"""
import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def store():
    return Bookstore({"A": 5})       # fresh state per test


def test_initial_stock_is_five(store):
    assert store.stock["A"] == 5


def test_place_order_reduces_stock(store):
    store.place("O1", "A", 2, 1000)
    assert store.stock["A"] == 3


def test_unknown_order_cannot_be_shipped(store):
    with pytest.raises(KeyError):
        store.ship("NOPE")
