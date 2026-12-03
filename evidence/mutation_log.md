# Controlled Mutation Experiment

Baseline: corrected implementation, 2 passing starter tests, and 42 passing expanded tests before the additional M8 test. Each mutant was one change applied alone. For each mutant, we ran:

1. `python -m pytest tests/test_starter.py -q`
2. `python -m pytest -q --tb=line`

After recording the outcome, we restored the changed application file with `git restore -- <file>` and verified the passing baseline and clean Git status. No active mutant was committed.

| ID | Location | Original -> mutant | Starter suite | Expanded suite before extra test | Classification |
|---|---|---|---|---|---|
| M1 | pricing.py: premium threshold | `subtotal >= 10000` -> `subtotal > 10000` | 2 passed | 3 failed, 39 passed | Killed |
| M2 | pricing.py: premium rate | `return 15` -> `return 14` | 2 passed | 5 failed, 37 passed | Killed |
| M3 | pricing.py: coupon rate | `return 5` -> `return 0` | 2 passed | 3 failed, 39 passed | Killed |
| M4 | pricing.py: free-shipping threshold | `subtotal >= 15000` -> `subtotal > 15000` | 2 passed | 5 failed, 37 passed | Killed |
| M5 | pricing.py: express fee | `return 1500` -> `return 1000` | 2 passed | 1 failed, 41 passed | Killed |
| M6 | pricing.py: discount arithmetic | `// 100` -> `/ 100` | 2 passed | 1 failed, 41 passed | Killed |
| M7 | orders.py: stock check | `quantity > self.stock[sku]` -> `quantity >= self.stock[sku]` | 2 passed | 1 failed, 41 passed | Killed |
| M8 | orders.py: cancellation restock | `+= order['quantity']` -> `+= 1` | 2 passed | 42 passed | Survived initially |

## Tests That Killed Each Mutant

- M1: `test_premium_discount_at_threshold[10000-15]` and the two premium 10,000-cent cases of `test_discount_decision_table`.
- M2: Both 15% cases of `test_premium_discount_at_threshold`, both premium 10,000-cent cases of `test_discount_decision_table`, and `test_free_shipping_uses_original_subtotal`.
- M3: The two non-premium coupon cases of `test_discount_decision_table` and `test_discount_is_rounded_down_to_cents`.
- M4: All four 15,000-cent cases of `test_shipping_decision_table` and `test_free_shipping_uses_original_subtotal`.
- M5: `test_shipping_decision_table[14999-False-True-1500]`.
- M6: `test_discount_is_rounded_down_to_cents`.
- M7: `test_order_can_use_exact_available_stock`.
- M8: No test initially. After adding `test_cancellation_restores_full_quantity`, the mutant caused 1 failed and 42 passed tests. Restoring the corrected code produced 43 passed tests.

## Mutation Scores

- Starter suite on the eight mutants: 0 killed, 8 survived. Score = 0 / (0 + 8) x 100 = **0%**.
- Expanded suite before the extra M8 test: 7 killed, 1 non-equivalent survived. Score = 7 / (7 + 1) x 100 = **87.5%**.
- Expanded suite after the extra M8 test: 8 killed, 0 survived. Score = 8 / (8 + 0) x 100 = **100%**.
- Equivalent: 0; invalid: 0; timeout: 0.

M8 was not equivalent: cancelling a two-unit order restored only one unit in the mutant. The added test exposed this missing behavior. Before that addition, the expanded suite had 100% statement and branch coverage but an 87.5% mutation score. Coverage showed which code ran; the mutant showed that the stock-restoration assertion was too narrow.