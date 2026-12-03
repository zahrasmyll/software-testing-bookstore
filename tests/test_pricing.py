import pytest

from bookstore.pricing import discount_rate, shipping_fee, order_total


@pytest.mark.parametrize(
    ("subtotal", "expected"),
    [(9999, 10), (10000, 15), (10001, 15)],
)
def test_premium_discount_at_threshold(subtotal, expected):
    assert discount_rate(subtotal, premium=True, coupon=False) == expected

@pytest.mark.parametrize(
    ("subtotal", "premium", "coupon", "expected"),
    [
        (9999, False, False, 0),
        (9999, False, True, 5),
        (9999, True, False, 10),
        (9999, True, True, 10),
        (10000, False, False, 0),
        (10000, False, True, 5),
        (10000, True, False, 15),
        (10000, True, True, 15),
    ],
)
def test_discount_decision_table(subtotal, premium, coupon, expected):
    assert discount_rate(subtotal, premium, coupon) == expected

@pytest.mark.parametrize(
    ("subtotal", "premium", "express", "expected"),
    [
        (14999, False, False, 1000),
        (14999, False, True, 1500),
        (14999, True, False, 500),
        (14999, True, True, 500),
        (15000, False, False, 0),
        (15000, False, True, 0),
        (15000, True, False, 0),
        (15000, True, True, 0),
    ],
)
def test_shipping_decision_table(subtotal, premium, express, expected):
    assert shipping_fee(subtotal, premium, express) == expected

def test_negative_subtotal_is_rejected():
    with pytest.raises(ValueError):
        discount_rate(-1, premium=False, coupon=False)
    with pytest.raises(ValueError):
        shipping_fee(-1, premium=False, express=False)
    with pytest.raises(ValueError):
        order_total(-1, premium=False, coupon=False, express=False)


def test_discount_is_rounded_down_to_cents():
    # 101 centin %5'i 5,05 centtir; indirim 5 cent olmalı.
    assert order_total(101, premium=False, coupon=True, express=False) == 1096


def test_free_shipping_uses_original_subtotal():
    # 15000 centten indirim düşse de kargo ücretsiz kalmalı.
    assert order_total(15000, premium=True, coupon=True, express=True) == 12750

def test_zero_subtotal_is_valid():
    assert discount_rate(0, premium=False, coupon=False) == 0
    assert order_total(0, premium=False, coupon=False, express=False) == 1000


def test_shipping_just_above_free_threshold():
    assert shipping_fee(15001, premium=False, express=True) == 0