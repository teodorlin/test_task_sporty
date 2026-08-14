# Automated Test Execution Evidence

## Environment

- Execution date: August 14, 2026
- Python: 3.12.13
- pytest: 9.1.1
- Requests: 2.34.2
- Selenium: 4.47.0
- Browser: Desktop Google Chrome 151.0.7922.109, headless
- User context: Valid candidate context supplied at runtime and omitted from repository files

## Command

```powershell
$env:QAE_USER_ID='<assigned-candidate-id>'
$env:QAE_HEADLESS='true'
.\.venv\Scripts\python.exe -m pytest -vv
```

## Final result

```text
collected 2 items

tests/api/test_stake_validation.py::test_below_minimum_stake_is_rejected_without_balance_change PASSED
tests/ui/test_successful_bet.py::test_successful_home_bet_has_consistent_receipt_and_balance FAILED

1 failed, 1 passed
```

## API test - Pass

The test submitted numeric stake `0.99` for a valid future match and HOME selection.

- Response: HTTP `422`
- Error code: `invalid_stake_min`
- Message: `Stake must be at least 1.00.`
- Balance result: unchanged

This verifies the minimum-stake API business rule and its non-mutation guarantee.

## UI E2E test - Fail

The test reset state, selected the first future match, entered EUR 10.00, verified the correct pre-submit payout, placed the bet, inspected the success receipt, and compared the UI with persisted API state.

Passed observations:

- A future HOME selection was added successfully.
- The pre-submit payout was EUR 16.00 for EUR 10.00 at odds of 1.60.
- The bet was accepted and a success receipt appeared.
- Receipt stake and odds were correct.
- Persisted balance decreased from EUR 120.00 to EUR 110.00.

Failed observations:

- Receipt match order was reversed: BUG-004.
- Receipt payout was EUR 20.00 instead of EUR 16.00: BUG-003.
- Header balance remained EUR 120.00 instead of EUR 110.00: BUG-006.

The pytest failure hook created a runtime screenshot under `artifacts/screenshots/`. Generated run artifacts are intentionally ignored; the equivalent submitted visual evidence is `TP-01-receipt.png`.

## Cleanup

The UI test calls the reset endpoint in a `finally` block. An independent post-run `GET /api/balance` returned HTTP `200` with the known persisted baseline of EUR 120.00.
