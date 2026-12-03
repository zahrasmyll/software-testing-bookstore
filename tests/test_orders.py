import pytest

from bookstore.orders import Bookstore


def test_order_can_use_exact_available_stock():
    store = Bookstore({"BOOK": 2})

    total = store.place("O1", "BOOK", quantity=2, unit_price=1000)

    assert total == 3000
    assert store.stock["BOOK"] == 0
    assert store.orders["O1"]["status"] == "PLACED"


def test_shipped_order_cannot_be_cancelled():
    store = Bookstore({"BOOK": 3})
    store.place("O1", "BOOK", quantity=1, unit_price=1000)
    store.ship("O1")

    with pytest.raises(ValueError):
        store.cancel("O1")

    assert store.stock["BOOK"] == 2
    assert store.orders["O1"]["status"] == "SHIPPED"

@pytest.mark.parametrize(
    ("sku", "quantity", "unit_price"),
    [
        ("MISSING", 1, 1000),
        ("BOOK", 0, 1000),
        ("BOOK", -1, 1000),
        ("BOOK", 4, 1000),
        ("BOOK", 1, 0),
        ("BOOK", 1, -1),
    ],
)
def test_invalid_order_leaves_state_unchanged(sku, quantity, unit_price):
    store = Bookstore({"BOOK": 3})

    with pytest.raises(ValueError):
        store.place("O1", sku, quantity, unit_price)

    assert store.stock == {"BOOK": 3}
    assert store.orders == {}

def test_cancellation_restores_stock_only_once():
    store = Bookstore({"BOOK": 3})
    store.place("O1", "BOOK", 1, 1000)

    store.cancel("O1")
    assert store.stock["BOOK"] == 3
    assert store.orders["O1"]["status"] == "CANCELLED"

    with pytest.raises(ValueError):
        store.cancel("O1")
    assert store.stock["BOOK"] == 3
    assert store.orders["O1"]["status"] == "CANCELLED"


def test_shipped_order_cannot_be_shipped_again():
    store = Bookstore({"BOOK": 3})
    store.place("O1", "BOOK", 1, 1000)

    store.ship("O1")
    assert store.stock["BOOK"] == 2
    assert store.orders["O1"]["status"] == "SHIPPED"

    with pytest.raises(ValueError):
        store.ship("O1")
    assert store.stock["BOOK"] == 2
    assert store.orders["O1"]["status"] == "SHIPPED"


def test_cancelled_order_cannot_be_shipped():
    store = Bookstore({"BOOK": 3})
    store.place("O1", "BOOK", 1, 1000)
    store.cancel("O1")

    with pytest.raises(ValueError):
        store.ship("O1")
    assert store.stock["BOOK"] == 3
    assert store.orders["O1"]["status"] == "CANCELLED"


def test_unknown_order_id_raises_key_error():
    store = Bookstore({"BOOK": 3})

    with pytest.raises(KeyError):
        store.ship("MISSING")
    with pytest.raises(KeyError):
        store.cancel("MISSING")

    assert store.stock == {"BOOK": 3}
    assert store.orders == {}

def test_duplicate_order_id_leaves_state_unchanged():
    store = Bookstore({"BOOK": 3})
    store.place("O1", "BOOK", 1, 1000)
    original_order = dict(store.orders["O1"])

    with pytest.raises(ValueError):
        store.place("O1", "BOOK", 1, 1000)

    assert store.stock == {"BOOK": 2}
    assert store.orders == {"O1": original_order}


def test_valid_order_stores_calculated_total():
    store = Bookstore({"BOOK": 3})

    total = store.place(
        "O1", "BOOK", quantity=2, unit_price=2500, premium=True
    )

    assert total == 5000
    assert store.orders["O1"]["total"] == 5000
    assert store.orders["O1"]["status"] == "PLACED"
    assert store.stock["BOOK"] == 1

def test_zero_stock_rejects_positive_order_without_changes():
    store = Bookstore({"BOOK": 0})

    with pytest.raises(ValueError):
        store.place("O1", "BOOK", 1, 1000)

    assert store.stock == {"BOOK": 0}
    assert store.orders == {}

def test_minimum_positive_unit_price():
    store = Bookstore({"BOOK": 2})

    total = store.place("O1", "BOOK", quantity=1, unit_price=1)

    assert total == 1001
    assert store.stock["BOOK"] == 1
    assert store.orders["O1"]["total"] == 1001

def test_cancellation_restores_full_quantity():
    store = Bookstore({"BOOK": 3})
    store.place("O1", "BOOK", quantity=2, unit_price=1000)
    assert store.stock["BOOK"] == 1

    store.cancel("O1")

    assert store.stock["BOOK"] == 3
    assert store.orders["O1"]["status"] == "CANCELLED"