

from bookstore.pricing import discount_rate


def test_coupon_discount():
    coupon = True
    assert discount_rate(1000, premium=False, coupon=coupon) == 5