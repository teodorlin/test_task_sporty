# Execution Results - Single Bet Placement

## Execution summary

- Formal scenario execution: Complete
- Formal scenario results: 1 Pass, 2 Fail
- Automated test execution: Complete
- Automated test results: 1 Pass, 1 Fail due to three previously confirmed defects
- Exploratory testing: Complete within the documented scope
- Confirmed defects: 13 total - 3 Critical, 5 High, 5 Medium
- Browser: Desktop Google Chrome 151.0.7922.109
- Candidate context: Validated
- Initial observed balance: EUR 125.50
- Controlled reset response: EUR 125.50
- Persisted balance immediately after reset: EUR 120.00
- Baseline status: Failed to establish the specified EUR 125.50 state; see BUG-002
- Final persisted balance after cleanup: EUR 120.00

## Execution conclusion

The release candidate is not suitable for production use in its current state. The UI demonstrates effective stake-boundary and insufficient-balance validation, but critical backend and transaction-confirmation failures bypass or contradict those protections.

The highest release risks are:

- Backend acceptance of bets above available balance, including persistence of a negative balance: BUG-008.
- Incorrect payout shown in the success receipt: BUG-003.
- Stale displayed balances after successful placement: BUG-006.
- Cross-layer inconsistencies in match ordering, currency, payout calculation, and reset state.

Critical and High defects should be resolved and the affected financial journeys regression-tested before release.

## Automated test results

The two required automated tests were executed on August 14, 2026, using Python 3.12.13, pytest 9.1.1, Requests 2.34.2, Selenium 4.47.0, and desktop Chrome 151.0.7922.109.

- `test_below_minimum_stake_is_rejected_without_balance_change`: **Pass**. A numeric EUR 0.99 stake returned HTTP `422` with `invalid_stake_min`, and the persisted balance was unchanged.
- `test_successful_home_bet_has_consistent_receipt_and_balance`: **Fail**. The automated journey selected the first future match, verified the correct pre-submit payout, placed a EUR 10.00 HOME bet, received a success receipt, and verified the correct persisted EUR 10.00 deduction. It then reproduced the reversed match order (BUG-004), incorrect receipt payout (BUG-003), and stale header balance (BUG-006).
- Suite result: **1 passed, 1 failed**. A non-zero suite exit is expected while the three product defects remain open.
- Cleanup: The UI test reset state in a `finally` block. An independent balance read after the run confirmed the known EUR 120.00 persisted baseline.

Sanitized output and test-to-defect traceability are recorded below and in the linked evidence.

The [Allure report](https://teodorlin.github.io/test_task_sporty/) presents the two automated results with steps, status, defect links, and runtime attachments. The manual and exploratory outcomes remain in this document as the canonical execution record.

## Results

### TP-01 - Successful single-bet placement preserves financial and receipt consistency

- **Execution date:** August 14, 2026
- **Result:** Fail
- **Starting balance:** EUR 120.00, using the documented BUG-002 baseline deviation
- **Match:** Bayern Munich vs Dortmund
- **Selection:** HOME
- **Odds:** 1.60
- **Stake:** EUR 10.00
- **Expected payout:** EUR 16.00
- **Expected remaining balance:** EUR 110.00

#### Passed checks

- The header and bet slip initially agreed on EUR 120.00.
- Selecting HOME populated exactly one bet-slip selection with the correct match, selection, and odds.
- The pre-submit payout was correctly calculated as EUR 16.00.
- Place Bet was enabled for the valid stake.
- The button entered the **PLACING...** state.
- The request resolved successfully with HTTP `200`.
- The receipt contained a non-empty bet ID, stake, odds, and placement time.
- The API response and persisted balance both showed the correct EUR 10.00 deduction to `110`.
- The active bet-slip selection was cleared when success was processed.

#### Failed checks

- The receipt showed EUR 20.00 instead of the expected EUR 16.00 payout: BUG-003.
- The receipt showed Dortmund vs Bayern Munich instead of Bayern Munich vs Dortmund: BUG-004.
- The place-bet response reported `USD` instead of `EUR`: BUG-005.
- The header and bet-slip balances remained EUR 120.00 instead of updating to EUR 110.00: BUG-006.

#### Not evaluated

- The receipt's Close action was not evaluated in this run because the controlled browser session ended with the receipt open. The scenario had already failed on four independent assertions; Close behavior remains scheduled for focused exploratory testing.

#### Cleanup

- The reset endpoint was called after execution.
- It again reported EUR 125.50 while the independently verified persisted balance returned to EUR 120.00, consistent with BUG-002.

#### Evidence

- `evidence/TP-01-pre-submit.png`
- `evidence/TP-01-receipt.png`
- `evidence/api-responses.md#tp-01---successful-placement-response`

### TP-02 - Stake validation enforces required, format, precision, minimum, and maximum rules

- **Execution date:** August 14, 2026
- **Result:** Pass
- **Starting balance:** EUR 120.00
- **Ending balance:** EUR 120.00
- **Selection used:** Bayern Munich vs Dortmund, HOME at 1.60

#### Passed checks

- Blank and non-numeric stakes could not be submitted.
- The UI rejected `0.99` with the required minimum-stake message.
- The UI accepted `1.00`, confirming the minimum defined by the business-rule table, required copy, and OpenAPI schema.
- The UI accepted `1.01`, `10.10`, and `100.00` with correct payout previews.
- The UI did not retain the third decimal from `1.001`, leaving the valid value `1.00`.
- The UI rejected `100.01` with the required maximum-stake message.
- Missing, non-numeric, below-minimum, over-precision, and above-maximum API stakes each returned HTTP `422` with the appropriate error code and message.
- Persisted balance remained EUR 120.00 after every invalid API request.

#### Related defects

- None discovered during TP-02.

#### Evidence

- `evidence/api-responses.md#tp-02---stake-validation`
- `evidence/TP-02-ui-minimum.png`
- `evidence/TP-02-ui-precision.png`
- `evidence/TP-02-ui-maximum.png`

### TP-03 - Insufficient funds are rejected without changing balance

- **Execution date:** August 14, 2026
- **Result:** Fail
- **Starting balance:** EUR 120.00
- **Setup transaction:** Valid EUR 100.00 API bet
- **Balance after setup:** EUR 20.00
- **Insufficient stake:** EUR 20.01

#### Passed checks

- The valid setup bet reduced persisted balance from EUR 120.00 to EUR 20.00.
- Chrome displayed the EUR 20.00 header balance.
- The UI recognized EUR 20.01 as insufficient, displayed **Insufficient balance**, and disabled Place Bet.
- No UI placement request or receipt was produced for the insufficient stake.

#### Failed checks

- The active bet slip omitted the available-balance value required by the specification: BUG-007.
- The API accepted the EUR 20.01 stake with HTTP `200` instead of rejecting it with `422`: BUG-008.
- The API persisted a negative balance of `-0.01`: BUG-008.
- The API returned a payout of `32.01` while the UI preview showed EUR 32.02: BUG-009.

#### Cleanup

- The reset endpoint was called immediately after the negative balance was confirmed.
- Persisted balance returned to the known EUR 120.00 baseline; the reset response again exhibited BUG-002.

#### Evidence

- `evidence/TP-03-ui-insufficient-balance.png`
- `evidence/api-responses.md#tp-03---insufficient-balance`

## Exploratory testing notes

Focused exploratory testing was completed after the three formal scenarios.

### Passed areas

- Single-selection replacement
- Per-selection remove and Remove All
- Sampled single-day and inclusive date-range filters
- Success-receipt Close behavior
- Missing-authentication rejection
- Non-object JSON rejection
- POST method rejection on the matches endpoint
- Invalid-selection rejection

### Failed areas

- Exact inclusive odds boundaries: BUG-010
- Invalid odds-range validation: BUG-011
- Malformed JSON response classification: BUG-012
- Unsupported GET method on place-bet: BUG-013

### Inconclusive area

- Error-modal Rebet, Close, top-right X, and repeated-submit behavior could not be observed reliably within the controlled-failure exploratory window. No defect conclusion was made.

Exact odds-boundary and invalid-range UI states are retained in `evidence/EXP-odds-invalid-range.png` and `evidence/EXP-odds-invalid-applied.png`. The protocol response codes are recorded in the Passed and Failed areas above.

## Defect summary

### Critical

- BUG-003 - Incorrect potential payout on the success receipt
- BUG-006 - Stale balances after successful placement
- BUG-008 - Over-balance bet accepted and negative balance persisted

### High

- BUG-001 - Past events returned as upcoming betting inventory
- BUG-002 - Reset response differs from persisted balance
- BUG-004 - Home and away teams reversed on receipt
- BUG-005 - Place-bet response reports the wrong currency
- BUG-009 - API payout differs from the UI calculation

### Medium

- BUG-007 - Active bet slip omits available balance
- BUG-010 - Inclusive odds boundaries are excluded
- BUG-011 - Invalid odds range is accepted without feedback
- BUG-012 - Malformed JSON is misclassified as a server error
- BUG-013 - Unsupported GET method returns success

Full reproduction details and business impact are maintained in `bug-reports.md`.

## Coverage boundaries

### Tested

- Core successful single-bet journey through UI and API
- Receipt data and balance consistency
- Stake required, type, minimum, maximum, and precision validation
- Insufficient-balance protection in UI and API
- Single-selection replacement and both removal controls
- Sampled single-day and inclusive date-range filtering
- Inclusive and invalid odds filtering
- Receipt Close behavior
- API authentication, malformed and non-object bodies, unsupported methods, and invalid selection
- Reset response versus persisted-state consistency

### Not formally executed or inconclusive

- Error-modal Rebet, Close, and top-right X behavior
- Concurrent in-progress conflict response (`409`)
- Repeated-submit behavior under a real delayed failure
- Full combinatorial date and odds filter coverage
- Accessibility, responsive/mobile behavior, performance, security, and cross-browser coverage
- Live betting, accumulators, other sports, and mobile-specific UX, which are explicitly out of product scope

## Evidence index

### API evidence

- `evidence/api-responses.md`

### TP-01

- `evidence/TP-01-pre-submit.png`
- `evidence/TP-01-receipt.png`
- `evidence/api-responses.md#tp-01---successful-placement-response`

### TP-02

- `evidence/api-responses.md#tp-02---stake-validation`
- `evidence/TP-02-ui-minimum.png`
- `evidence/TP-02-ui-precision.png`
- `evidence/TP-02-ui-maximum.png`

### TP-03

- `evidence/TP-03-ui-insufficient-balance.png`
- `evidence/api-responses.md#tp-03---insufficient-balance`

### Exploratory

- `evidence/EXP-odds-invalid-range.png`
- `evidence/EXP-odds-invalid-applied.png`
