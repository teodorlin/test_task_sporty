# Test Plan - Single Bet Placement

## Objective and scope

Validate the highest-risk behaviour of the desktop single-bet flow across the UI and API: match selection, bet-slip state, monetary validation, placement, receipt data, balances, recovery, and filtering.

Live betting, accumulators, other sports, and mobile-specific UX are outside scope.

## Environment and test controls

- Application: https://qae-assignment-tau.vercel.app/
- API documentation: https://qae-assignment-tau.vercel.app/api/docs
- Browser: Latest desktop Chrome
- Currency: EUR
- Specified reset balance: EUR 125.50
- Candidate context: supplied at runtime and never stored in the repository

Every scenario uses a genuinely future match from the live API. Balance-changing scenarios begin with a reset, independently verify persisted state, and restore state afterward. Expected balances are calculated from the verified starting balance rather than trusting a mutation response.

Unresolved requirements are recorded separately in [potential-issues.md](potential-issues.md). Until clarified, this plan treats EUR 1.00 as the valid minimum stake because it is supported by the business-rule table, required UI message, and API schema.

## Prioritization

Priority is based on financial impact, transaction integrity, likelihood of customer harm, and importance to the core betting journey.

## TP-01 - Successful placement preserves transaction consistency

- **Priority:** Critical
- **Type:** UI end-to-end happy path
- **Risk:** Incorrect bet details, payout, or balance can cause direct financial loss.
- **Data:** Future match, HOME selection, EUR 10.00 stake

### Steps

1. Reset and independently record starting balance `B`.
2. Record a future match's teams and HOME odds, then select HOME.
3. Verify the bet slip contains exactly that match, selection, and odds.
4. Enter EUR 10.00 and verify payout equals `10.00 × odds`, rounded to two decimals.
5. Place the bet once and verify the placing state resolves to one success receipt.
6. Compare receipt bet ID, timestamp, team order, selection, stake, odds, and payout with the pre-submit values.
7. Close the receipt and verify the selection and stake are cleared.
8. Verify header, bet-slip, and persisted API balances equal `B - 10.00`.

### Expected result

One bet is created. Preview, receipt, and API values agree; exactly EUR 10.00 is deducted everywhere; closing the receipt returns an empty bet slip.

## TP-02 - Stake validation enforces required and boundary rules

- **Priority:** Critical
- **Type:** UI and API negative/boundary validation
- **Risk:** Invalid monetary input can produce incorrect transactions or inconsistent cross-layer behaviour.
- **Data:** blank, `abc`, `0.99`, `1.00`, `1.01`, `1.001`, `10.10`, `100.00`, `100.01`

### Steps

1. Select one valid future outcome and record the balance.
2. Verify blank and `abc` cannot be submitted.
3. Verify `0.99` is rejected with minimum-stake feedback.
4. Verify `1.001` is rejected for excessive precision.
5. Verify `100.01` is rejected with maximum-stake feedback.
6. Verify `1.00`, `1.01`, `10.10`, and `100.00` are accepted and show correct payout previews.
7. Repeat representative invalid cases against `POST /api/place-bet`.
8. Verify semantic API failures return `422` with appropriate codes and no attempt changes balance.

### Expected result

Only valid values within EUR 1.00–100.00 and at most two decimal places are accepted. UI and API feedback agree, payouts are correct, and invalid attempts never mutate balance.

## TP-03 - Insufficient funds are rejected without mutation

- **Priority:** Critical
- **Type:** UI and API negative business rule
- **Risk:** Accepting an over-balance stake creates direct financial and regulatory exposure.
- **Data:** EUR 100.00 setup bet; stake EUR 0.01 above the resulting balance

### Steps

1. Reset and independently record starting balance `B`.
2. Place the EUR 100.00 setup bet and verify persisted balance `B - 100.00`.
3. Enter a stake EUR 0.01 above that balance in the UI.
4. Verify insufficient-balance feedback, disabled placement, and no success receipt.
5. Verify displayed and persisted balances remain unchanged.
6. Submit the equivalent request directly to `POST /api/place-bet`.
7. Verify rejection and confirm persisted balance is still unchanged.

### Expected result

UI and API reject the over-balance stake, create no transaction, and preserve every balance representation.

## TP-04 - Selection replacement and removal clear state

- **Priority:** High
- **Type:** UI state management
- **Risk:** Stale or multiple selections can place a bet on the wrong outcome.
- **Data:** Two future matches and multiple outcomes

### Steps

1. Select HOME on the first match and verify one bet-slip selection.
2. Select DRAW on another match and verify it replaces the first selection.
3. Enter a valid stake, then select AWAY on the first match.
4. Verify match, outcome, odds, and payout all refresh without stale data.
5. Use the per-selection remove control and verify all slip values clear.
6. Repopulate the slip, use **Remove All**, and verify state clears without balance mutation.

### Expected result

The slip never contains more than one selection. Replacement recalculates all dependent values, and both removal controls clear the slip without changing balance.

## TP-05 - Placement failure and retry resolve safely

- **Priority:** High
- **Type:** UI resilience and concurrency
- **Risk:** Ambiguous or repeated submission can create duplicate bets or deductions.
- **Data:** Valid future selection and stake; controlled placement failure

### Steps

1. Intercept the next placement request with a controlled server failure.
2. Place once and verify the placing state resolves to the specified error modal.
3. Restore the network, choose **Rebet**, and verify exactly one retry uses the retained details.
4. Repeat the failure and verify **Close** clears the selection and stake.
5. Repeat and verify the top-right `X` behaves like **Close**.
6. Attempt a duplicate submission while another placement is in progress.
7. Verify the API returns `409` and produces only one final transaction outcome.

### Expected result

Every attempt ends in one unambiguous state. Rebet retries once, close controls clear state, and concurrent submission cannot create duplicate bets or deductions.

## TP-06 - Date and odds filters enforce valid inclusive ranges

- **Priority:** Medium
- **Type:** UI functional and boundary validation
- **Risk:** Incorrect filtering hides eligible events or shows misleading results.
- **Data:** Live dates and odds derived from `GET /api/matches`

### Steps

1. Record representative dates, odds, and the unfiltered result set.
2. Apply a single-date filter and verify every result matches that date.
3. Apply a date range and verify both boundaries are included.
4. Apply an odds range equal to known odds and verify inclusive boundaries.
5. Apply a valid filter with no matches and verify a clear empty state.
6. Verify reversed date and odds ranges are rejected with feedback.
7. Clear filters and verify the original results return without changing bet or balance state.

### Expected result

Valid filters return only matching events with inclusive boundaries. Invalid ranges are rejected, empty results are clear, and clearing restores the original list.

## Execution order

Execute the three Critical scenarios first: TP-01, TP-02, then TP-03. Run TP-04 and TP-05 next because they protect selection and transaction recovery. Run TP-06 last. See [execution-results.md](execution-results.md) for completed, exploratory, and inconclusive outcomes.
