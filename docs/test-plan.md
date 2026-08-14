# Test Plan - Single Bet Placement

## Objective

Validate the highest-risk behavior of the single-bet placement flow across the desktop UI and backend API.

## Scope

### In scope

- Upcoming football matches
- Single-outcome selection
- Bet slip behavior
- Stake validation
- Bet placement and receipt
- Balance consistency
- Error handling
- Date and odds filters
- Relevant API validation and protocol behavior

### Out of scope

- Live betting
- Accumulators or multi-bets
- Other sports
- Mobile-specific UX

## Test environment

- Application: https://qae-assignment-tau.vercel.app/
- Browser: Latest desktop Chrome
- API documentation: https://qae-assignment-tau.vercel.app/api/docs
- Currency: EUR
- Initial configured balance: EUR 125.50
- Candidate user ID: supplied through local configuration

## Assumptions and specification questions

- The business-rule table, required UI message, and OpenAPI schema define the minimum valid stake as EUR 1.00. A separate validation row states EUR 1.01. Until clarified, EUR 1.00 is treated as the expected valid minimum and the contradiction is recorded as a specification question.
- Test execution must use the candidate-specific user context.
- Balance-affecting scenarios must begin from a known state and verify both the response and persisted balance.

## Prioritization approach

Scenarios are prioritized by financial impact, transaction integrity, likelihood of customer harm, and importance to the core betting journey.

## Test scenarios

### TP-01 - Successful single-bet placement preserves financial and receipt consistency

- **Priority:** Critical
- **Type:** End-to-end happy path
- **Risk rationale:** Bet placement is the core revenue journey. Incorrect selection details, payout, receipt, or balance could create direct financial loss and undermine customer trust.

#### Preconditions

- Candidate user context is valid.
- Balance has been reset to EUR 125.50 and verified through `GET /api/balance`.
- At least one genuinely upcoming match is available.
- No selection or stake is active in the bet slip.

#### Test data

- Match: a match with `kickoffDate` later than the execution date
- Selection: HOME (`1`)
- Stake: EUR 10.00
- Expected payout: `10.00 x displayed home odds`, rounded to two decimal places
- Expected remaining balance: EUR 115.50

#### Steps

1. Open the application with the candidate user ID in the query string.
2. Record the header balance and bet-slip balance.
3. Record the selected match's home team, away team, kickoff date, and home odds.
4. Select the match's HOME (`1`) odds button.
5. Verify the bet slip shows exactly that match, selection, and odds.
6. Enter a stake of `10.00`.
7. Verify the displayed potential payout equals `10.00 x odds`.
8. Click **Place Bet** once.
9. Verify the button enters the **Placing...** state and resolves to one final outcome.
10. Verify a success receipt appears.
11. Compare the receipt's bet ID, match order, selection, stake, odds, payout, and timestamp with the pre-submit values.
12. Close the receipt.
13. Verify the active selection and stake are cleared.
14. Verify both displayed balances equal EUR 115.50.
15. Call `GET /api/balance` and verify the persisted balance is EUR 115.50.

#### Expected result

- Only one placement occurs.
- The potential payout is mathematically correct.
- The receipt contains a non-empty bet ID and timestamp and preserves the home-versus-away order.
- Receipt stake, odds, and payout match the values shown before submission.
- Exactly EUR 10.00 is deducted from the initial balance in the header, bet slip, and API state.
- Closing the receipt returns the user to the main flow without an active selection or stake.

#### Cleanup

- Reset the balance and verify that persisted state returns to EUR 125.50 before another financial scenario.

### TP-02 - Stake validation enforces required, format, precision, minimum, and maximum rules

- **Priority:** Critical
- **Type:** Negative and boundary validation
- **Risk rationale:** Weak monetary validation can permit invalid transactions, incorrect payouts, or inconsistent behavior between the UI and API.

#### Preconditions

- Candidate user context is valid.
- Balance is EUR 125.50.
- One valid upcoming match and outcome are selected.

#### Test data

- Missing: blank value
- Non-numeric: `abc`
- Below minimum: `0.99`
- Assumed valid minimum: `1.00`
- Valid precision: `1.01`, `10.10`, `100.00`
- Invalid precision: `1.001`
- Above maximum: `100.01`

The expected minimum follows the business-rule table, required UI message, and OpenAPI schema: EUR 1.00. The conflicting EUR 1.01 validation row remains a specification clarification.

#### Steps

1. Leave the stake blank and attempt to place the bet.
2. Enter `abc` and observe whether the input rejects the characters or shows validation feedback.
3. Enter `0.99` and attempt to place the bet.
4. Enter `1.001` and attempt to place the bet.
5. Enter `100.01` and attempt to place the bet.
6. For each invalid value, verify no placement request succeeds and the balance remains unchanged.
7. Enter `1.00` and verify it is accepted as the minimum valid stake.
8. Enter `1.01`, `10.10`, and `100.00` individually and verify each is accepted with a correctly calculated payout.
9. Repeat representative invalid cases directly against `POST /api/place-bet`.
10. Verify semantic validation failures return HTTP `422` with an appropriate error code and message.

#### Expected result

- Blank stake cannot be submitted.
- Non-numeric characters are not accepted as a valid stake.
- `0.99` is rejected with the minimum-stake feedback.
- `1.001` is rejected for invalid precision.
- `100.01` is rejected with the maximum-stake feedback.
- `1.00`, `1.01`, `10.10`, and `100.00` are accepted input boundaries and produce correct payout previews.
- Invalid UI and API attempts do not change the balance.
- The UI displays at least the specified copy where applicable: **Minimum stake is EUR 1.00** and **Maximum stake is EUR 100.00**, rendered with the euro symbol in the product.

#### Cleanup

- Remove the active selection and stake. Reset the balance if any valid boundary is submitted during execution.

### TP-03 - Insufficient funds are rejected without changing balance

- **Priority:** Critical
- **Type:** Negative business-rule validation
- **Risk rationale:** Accepting a stake above available funds exposes the operator to direct financial and regulatory risk. A failed attempt must not mutate money state.

#### Preconditions

- Candidate user context is valid.
- Balance has been reset to EUR 125.50.
- A valid upcoming match is available.

#### Test data

- State-setup bet: EUR 100.00
- Balance after setup: EUR 25.50
- Insufficient stake: EUR 25.51

#### Steps

1. Place a valid EUR 100.00 setup bet and verify the persisted balance becomes EUR 25.50.
2. Return to the main flow and select a valid upcoming match and outcome.
3. Enter a stake of `25.51`.
4. Attempt to place the bet.
5. Verify the UI shows **Insufficient balance** and does not show a success receipt.
6. Verify the header and bet-slip balances remain EUR 25.50.
7. Call `GET /api/balance` and verify the persisted balance remains EUR 25.50.
8. Submit an equivalent over-balance request directly to `POST /api/place-bet`.
9. Verify the API rejects it and does not mutate the persisted balance.

#### Expected result

- The UI and API both reject a stake that exceeds the current balance even when it is below the per-bet maximum.
- The UI displays **Insufficient balance**.
- No receipt or successful transaction is created.
- All balance representations remain EUR 25.50 after each rejected attempt.

#### Cleanup

- Reset the balance and verify both the reset response and a subsequent `GET /api/balance` report EUR 125.50.

### TP-04 - A new odds selection replaces the previous selection and removal controls clear state

- **Priority:** High
- **Type:** State-management and interaction
- **Risk rationale:** Stale or multiple selections can cause a customer to place a bet on the wrong outcome or violate the single-bet product constraint.

#### Preconditions

- Candidate user context is valid.
- At least two upcoming matches are available.
- No active bet-slip selection exists.

#### Steps

1. Select HOME (`1`) on the first match.
2. Verify the bet slip shows one selection with the first match's details and odds.
3. Select DRAW (`X`) on a different match.
4. Verify the second selection replaces the first and the bet slip still contains exactly one selection.
5. Enter a valid stake and record the payout preview.
6. Select AWAY (`2`) on the first match.
7. Verify the match, selection, odds, and payout update consistently without retaining stale data.
8. Click the per-selection remove (`x`) control.
9. Verify selection, stake, and payout are cleared.
10. Create another selection and enter a stake.
11. Click **Remove All**.
12. Verify the complete bet-slip state is cleared and no balance change occurs.

#### Expected result

- The bet slip never contains more than one active selection.
- Each replacement uses the correct match, outcome, and odds.
- Payout is recalculated when the selected odds change.
- Both removal methods clear selection and stake without affecting balance.

### TP-05 - Placement failure resolves safely and retry/close actions follow defined behavior

- **Priority:** High
- **Type:** Resilience and concurrency
- **Risk rationale:** Ambiguous or repeated submissions can create duplicate bets, while incorrect recovery controls can leave users uncertain about whether money was committed.

#### Preconditions

- Candidate user context is valid.
- A valid upcoming selection and stake are present.
- Browser network interception or an equivalent controlled failure mechanism is available.

#### Steps

1. Intercept the next `POST /api/place-bet` call and return a controlled server failure.
2. Click **Place Bet** once.
3. Verify **Placing...** appears and resolves to an error modal titled **Something went wrong**.
4. Verify the modal body explains that processing failed and suggests retrying.
5. Restore normal network behavior and click **Rebet**.
6. Verify the modal closes and placement is retried once using the retained selection and stake.
7. Repeat the controlled failure, then click **Close**.
8. Verify the modal closes and clears the selection and stake.
9. Repeat the controlled failure, then use the top-right `X`.
10. Verify `X` behaves exactly like **Close**.
11. During a separate placement, attempt a duplicate concurrent submission for the same user.
12. Verify the API protects the in-progress transaction with HTTP `409` and only one final outcome is produced.

#### Expected result

- Every placement leaves the UI in exactly one final success or failure state.
- Rebet retries once and retains the intended bet details until the retry resolves.
- Close and top-right `X` both clear selection and stake.
- Duplicate interaction does not create duplicate successful bets or duplicate balance deductions.

#### Cleanup

- Restore normal network behavior and reset the balance if a retry succeeds.

### TP-06 - Date and odds filters apply inclusive boundaries and reject invalid ranges

- **Priority:** Medium
- **Type:** Functional, boundary, and validation
- **Risk rationale:** Incorrect filtering makes eligible events difficult to find and can display events outside a customer's stated criteria, although it does not directly execute a transaction.

#### Preconditions

- Candidate user context is valid.
- The unfiltered match response contains events across multiple dates and odds values.
- Expected results are derived from the current `GET /api/matches` response before filtering.

#### Steps

1. Record the unfiltered match count and representative date and odds values.
2. Apply a single-day date filter for a date present in the data.
3. Verify every displayed match has exactly that kickoff date.
4. Apply a date range whose start and end dates both contain matches.
5. Verify both boundary dates are included and no result falls outside the range.
6. Apply an odds range whose minimum and maximum exactly equal known displayed odds.
7. Verify results on both odds boundaries are included and out-of-range results are excluded.
8. Apply filters that legitimately return no matches and verify a clear empty state.
9. Enter an invalid date range where the start is after the end.
10. Enter an invalid odds range where the minimum is greater than the maximum.
11. Verify each invalid range is rejected with clear feedback and does not silently apply misleading results.
12. Clear all filters and verify the original match collection returns.

#### Expected result

- Single-day and range filters return only matching events.
- Date and odds range boundaries are inclusive.
- Empty valid searches produce a clear empty state.
- Invalid ranges are rejected with understandable feedback.
- Clearing filters restores the unfiltered list and does not change selection or balance state.

## Formal execution order

The three highest-priority scenarios will be executed in this order:

1. TP-01 - Successful single-bet placement
2. TP-02 - Stake validation boundaries
3. TP-03 - Insufficient balance protection

Each scenario begins from a verified state. Cleanup is performed and confirmed before proceeding to the next scenario.
