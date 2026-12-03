# Test Design Notes

## Equivalence Partitions and Boundary Values

| Input | Valid partitions | Invalid partitions | Boundary values tested |
|---|---|---|---|
| Subtotal | 0; positive values below and at/above the 10,000 discount and 15,000 shipping thresholds | Negative values | -1, 0, 101, 9,999, 10,000, 10,001, 14,999, 15,000, 15,001 |
| Quantity | Positive quantity up to and including available stock | Zero, negative, or greater than stock | -1, 0, 1, stock - 1, stock, stock + 1; also stock = 0 |
| Unit price | Positive integer cents | Zero or negative | -1, 0, 1 or greater |
| SKU | Existing SKU | Unknown SKU | "BOOK", "MISSING" |
| Order ID | New ID | Duplicate ID | First and repeated use of "O1" |

Negative subtotals are tested separately because they must raise ValueError. Invalid orders are tested for both the exception and unchanged inventory/order state. Tests use a fresh Bookstore instance to avoid state leaking between cases.

## Discount Decision Tables

Negative subtotals are handled separately: they raise ValueError. For nonnegative subtotals, the conditions are subtotal >= 10,000, premium, and coupon.

### Complete table

| Rule | Subtotal >= 10,000 | Premium | Coupon | Discount |
|---|---|---|---|---:|
| D1 | No | No | No | 0% |
| D2 | No | No | Yes | 5% |
| D3 | No | Yes | No | 10% |
| D4 | No | Yes | Yes | 10% |
| D5 | Yes | No | No | 0% |
| D6 | Yes | No | Yes | 5% |
| D7 | Yes | Yes | No | 15% |
| D8 | Yes | Yes | Yes | 15% |

### Reduced table

| Rule | Subtotal >= 10,000 | Premium | Coupon | Discount |
|---|---|---|---|---:|
| RD1 | No | Yes | – | 10% |
| RD2 | Yes | Yes | – | 15% |
| RD3 | – | No | Yes | 5% |
| RD4 | – | No | No | 0% |

The coupon is irrelevant for premium customers because discounts do not stack. The threshold is irrelevant for non-premium customers. Therefore, the eight complete rules reduce to four without changing the expected outcomes. The eight combinations are implemented in test_discount_decision_table.

## Shipping Decision Tables

Negative subtotals are handled separately: they raise ValueError. For nonnegative subtotals, the conditions are subtotal >= 15,000, premium, and express.

### Complete table

| Rule | Subtotal >= 15,000 | Premium | Express | Shipping fee |
|---|---|---|---|---:|
| S1 | No | No | No | 1,000 cents |
| S2 | No | No | Yes | 1,500 cents |
| S3 | No | Yes | No | 500 cents |
| S4 | No | Yes | Yes | 500 cents |
| S5 | Yes | No | No | 0 cents |
| S6 | Yes | No | Yes | 0 cents |
| S7 | Yes | Yes | No | 0 cents |
| S8 | Yes | Yes | Yes | 0 cents |

### Reduced table

| Rule | Subtotal >= 15,000 | Premium | Express | Shipping fee |
|---|---|---|---|---:|
| RS1 | Yes | – | – | 0 cents |
| RS2 | No | Yes | – | 500 cents |
| RS3 | No | No | Yes | 1,500 cents |
| RS4 | No | No | No | 1,000 cents |

At or above 15,000 cents, both flags are irrelevant because shipping is free. Below the threshold, express is irrelevant for premium customers. The eight complete rules therefore reduce to four. The eight combinations are implemented in test_shipping_decision_table.

## Order State-Transition Table

| Current state | Action | Expected result | Stock effect | Test |
|---|---|---|---|---|
| No order with this ID | ship | KeyError; no order created | None | test_unknown_order_id_raises_key_error |
| No order with this ID | cancel | KeyError; no order created | None | test_unknown_order_id_raises_key_error |
| PLACED | ship | SHIPPED | None | test_shipped_order_cannot_be_shipped_again |
| PLACED | cancel | CANCELLED | Reserved quantity restored once | test_cancellation_restores_stock_only_once |
| SHIPPED | ship | ValueError; remains SHIPPED | None | test_shipped_order_cannot_be_shipped_again |
| SHIPPED | cancel | ValueError; remains SHIPPED | None | test_shipped_order_cannot_be_cancelled |
| CANCELLED | ship | ValueError; remains CANCELLED | None | test_cancelled_order_cannot_be_shipped |
| CANCELLED | cancel | ValueError; remains CANCELLED | None | test_cancellation_restores_stock_only_once |

A valid new order begins in PLACED status and reserves stock. SHIPPED and CANCELLED are terminal states. For invalid transitions, tests check both the exception and the unchanged state and inventory.

## Confirmed Defects

The expanded suite produced 33 passed and 5 failed test cases before correction. These failures represented three distinct defects. Its statement and branch coverage were both 100%, showing that full execution coverage did not guarantee correct behavior.

### DEF-1: Premium discount at 10,000 cents

- Requirement: A premium customer receives a 15% discount for a subtotal of at least 10,000 cents.
- Reproducing tests: test_premium_discount_at_threshold[10000-15] and the two premium 10,000-cent cases in test_discount_decision_table.
- Expected: 15% discount at exactly 10,000 cents.
- Actual: 10% discount.
- Cause and correction: The condition `subtotal > 10000` excluded the boundary. It was changed to `subtotal >= 10000`.
- Fix commit: b9b134d.

### DEF-2: Order using exactly the available stock

- Requirement: Ordering exactly the available stock is permitted.
- Reproducing test: test_order_can_use_exact_available_stock.
- Expected: An order for 2 units with stock 2 succeeds, leaves stock 0, and enters PLACED status.
- Actual: ValueError("insufficient stock").
- Cause and correction: The condition `quantity >= self.stock[sku]` rejected equality. It was changed to `quantity > self.stock[sku]`.
- Fix commit: 484d918.

### DEF-3: Cancellation of a shipped order

- Requirement: Only PLACED orders can be cancelled; SHIPPED is terminal. Invalid transitions must leave state and stock unchanged.
- Reproducing test: test_shipped_order_cannot_be_cancelled.
- Expected: ValueError; status remains SHIPPED and stock remains 2.
- Actual: No exception; status became CANCELLED and stock increased to 3.
- Cause and correction: Cancellation checked only for CANCELLED status. The guard was changed to reject every status other than PLACED.
- Fix commit: c09e31e.

## CI and Flaky-Test Investigation

The supplied GitHub Actions workflow runs on push and pull_request using ubuntu-latest and Python 3.12. It installs requirements, runs pytest with statement and branch coverage, and uploads coverage.xml with `if: always()`.

- Corrected baseline: 43 tests passed, 100% statement and branch coverage. Successful run: https://github.com/zahrasmyll/software-testing-bookstore/actions/runs/47132531838
- Temporary fault: premium discount `return 15` was changed to `return 14` in commit efb1575. CI detected 5 failed and 38 passed tests and exited with code 1. Failed run: https://github.com/zahrasmyll/software-testing-bookstore/actions/runs/47134770958
- Restoration: commit 52c2ec0 reverted the fault. Local tests returned to 43 passed, and the subsequent CI run succeeded: https://github.com/zahrasmyll/software-testing-bookstore/actions/runs/47135535466

A separate demonstration in `evidence/flaky_demo.py` initially chose the coupon flag randomly while always expecting a 5% discount. Across 10 independent runs, 7 passed and 3 failed. The application was correct; the test did not control its input. Setting `coupon = True` made the dependency deterministic. All 10 runs then passed. The before and after outputs are in `evidence/flaky_before_runs.txt` and `evidence/flaky_after_runs.txt`. The demonstration file is outside the final test suite's automatic discovery.