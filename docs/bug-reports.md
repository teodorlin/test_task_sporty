# Bug Reports - Single Bet Placement

Confirmed product defects are maintained separately from scenario execution results. Unresolved expectations remain in [potential-issues.md](potential-issues.md) until observable behaviour contradicts an agreed requirement.

## BUG-001 - Match API returns events whose kickoff dates are already in the past

- **Severity:** High
- **Status:** Open
- **Found during:** Initial read-only environment validation
- **Affected endpoint:** `GET /api/matches`

### Preconditions

- Current date is August 14, 2026.
- A valid candidate value is supplied in the `x-user-id` request header.

### Reproduction steps

1. Send `GET /api/matches` with the valid candidate `x-user-id` header.
2. Confirm that the response status is `200`.
3. Inspect the `kickoffDate` values in the returned match collection.
4. Compare them with the current date.

### Expected result

Only upcoming pre-match football events are returned. No event has a kickoff date earlier than the current date.

### Actual result

The endpoint returns 103 matches, including events with past kickoff dates. For example, `premier-league-manutd-chelsea` has `kickoffDate: 2026-02-27`, which is earlier than August 14, 2026.

### Business impact

Customers may be offered bets on events that have already occurred, creating transaction-integrity, settlement, regulatory, and trust risks.

### Evidence

- Read-only API observation captured on August 14, 2026.
- Representative response values are recorded in `evidence/api-responses.md#bug-001---past-event-returned`.

## BUG-002 - Reset-balance response does not match the persisted balance

- **Severity:** High
- **Status:** Open
- **Found during:** Controlled test-state setup
- **Affected endpoint:** `POST /api/reset-balance`

### Preconditions

- A valid candidate value is supplied in the `x-user-id` request header.

### Reproduction steps

1. Send `POST /api/reset-balance` with the valid candidate `x-user-id` header.
2. Confirm the response status is `200` and record its `balance` and `currency`.
3. Immediately send `GET /api/balance` using the same user context.
4. Compare the persisted balance with the reset response.

### Expected result

The reset response and the subsequently retrieved persisted state both report the initial configured balance of EUR 125.50.

### Actual result

The reset response reports success with a balance of EUR 125.50, but the immediate `GET /api/balance` response reports a persisted balance of EUR 120.00.

### Business impact

The service reports a successful financial-state reset that did not occur as stated, making subsequent balance calculations and test results unreliable and potentially misleading users or dependent systems.

### Evidence

- API responses captured on August 14, 2026.
- Both sanitized response bodies are recorded in `evidence/api-responses.md#bug-002---reset-response-differs-from-persisted-balance`.

## BUG-003 - Success receipt displays an incorrect potential payout

- **Severity:** Critical
- **Status:** Open
- **Found during:** TP-01 - Successful single-bet placement
- **Affected area:** Success receipt

### Reproduction steps

1. Begin with a displayed balance of EUR 120.00.
2. Select HOME for Bayern Munich vs Dortmund at odds of `1.60`.
3. Enter a stake of EUR 10.00.
4. Verify the pre-submit potential payout is EUR 16.00.
5. Place the bet and wait for the success receipt.

### Expected result

The receipt displays a potential payout of EUR 16.00, calculated as `10.00 x 1.60`, consistent with the pre-submit UI and API response.

### Actual result

The success receipt displays a potential payout of EUR 20.00. The pre-submit UI and successful API response both report EUR 16.00.

### Business impact

The customer receives a materially incorrect financial confirmation and may expect a return that differs from the accepted transaction, creating direct financial, complaint, and regulatory risk.

### Evidence

- `evidence/TP-01-pre-submit.png`
- `evidence/TP-01-receipt.png`
- `evidence/api-responses.md#tp-01---successful-placement-response`

## BUG-004 - Success receipt reverses the home and away teams

- **Severity:** High
- **Status:** Open
- **Found during:** TP-01 - Successful single-bet placement
- **Affected area:** Success receipt

### Reproduction steps

1. Select HOME for the upcoming match displayed as Bayern Munich vs Dortmund.
2. Place a valid EUR 10.00 bet.
3. Inspect the match shown in the success receipt.

### Expected result

The receipt preserves the source and API ordering and displays `Bayern Munich vs Dortmund`.

### Actual result

The receipt displays `Dortmund vs Bayern Munich`.

### Business impact

Reversing the teams makes the confirmed HOME selection ambiguous and can cause customers to believe their bet was accepted for the opposite team.

### Evidence

- `evidence/TP-01-pre-submit.png`
- `evidence/TP-01-receipt.png`

## BUG-005 - Successful place-bet API response reports USD instead of EUR

- **Severity:** High
- **Status:** Open
- **Found during:** TP-01 - Successful single-bet placement
- **Affected endpoint:** `POST /api/place-bet`

### Reproduction steps

1. Submit a valid bet through the UI for the candidate user.
2. Inspect the successful `POST /api/place-bet` response.
3. Compare the `currency` value with the specification and the balance endpoint.

### Expected result

The successful place-bet response reports `currency: "EUR"`.

### Actual result

The successful place-bet response reports `currency: "USD"`, while the UI uses euros and `GET /api/balance` reports `EUR`.

### Business impact

Conflicting currency data can cause integrations to interpret monetary values incorrectly and creates ambiguity about the currency of the accepted wager.

### Evidence

- Sanitized response body in `evidence/api-responses.md#tp-01---successful-placement-response`.

## BUG-006 - Displayed balances remain stale after successful bet placement

- **Severity:** Critical
- **Status:** Open
- **Found during:** TP-01 - Successful single-bet placement
- **Affected area:** Header and bet slip balance

### Reproduction steps

1. Begin with EUR 120.00 displayed in both the header and bet slip.
2. Place a valid EUR 10.00 bet.
3. Wait for the successful API response and success receipt.
4. Compare the displayed balances with the API response and an independent `GET /api/balance` request.

### Expected result

The header, bet slip, place-bet response, and persisted balance all show EUR 110.00 after the successful bet.

### Actual result

The place-bet response and persisted balance show `110`, but the header and bet slip continue to display EUR 120.00 while the success receipt is visible.

### Business impact

Customers may believe more funds are available than actually remain and could make decisions based on stale financial information.

### Evidence

- `evidence/TP-01-receipt.png`
- `evidence/api-responses.md#tp-01---successful-placement-response`

## BUG-007 - Active bet slip does not display the available balance

- **Severity:** Medium
- **Status:** Open
- **Found during:** TP-03 - Insufficient-balance protection
- **Affected area:** Bet slip

### Reproduction steps

1. Open the application with a valid user context and a persisted balance of EUR 20.00.
2. Select an outcome for an upcoming match.
3. Enter a stake of EUR 20.01.
4. Inspect the active bet slip.

### Expected result

The active bet slip shows the entered stake, available balance of EUR 20.00, and calculated potential payout.

### Actual result

The active bet slip shows the stake and potential payout but does not show the available balance. The balance remains visible only in the page header.

### Business impact

Customers must look outside the bet slip to understand why a stake is insufficient, reducing clarity at the point of transaction. The header partially mitigates the impact.

### Evidence

- `evidence/TP-03-ui-insufficient-balance.png`

## BUG-008 - Place-bet API accepts a stake above available balance and creates a negative balance

- **Severity:** Critical
- **Status:** Open
- **Found during:** TP-03 - Insufficient-balance protection
- **Affected endpoint:** `POST /api/place-bet`

### Preconditions

- Persisted balance is EUR 20.00.
- A valid upcoming match ID and selection are available.

### Reproduction steps

1. Send `POST /api/place-bet` with a stake of `20.01`.
2. Inspect the response status and body.
3. Immediately call `GET /api/balance` using the same user context.

### Expected result

The API returns HTTP `422` with an insufficient-balance error and leaves the persisted balance at EUR 20.00.

### Actual result

The API returns HTTP `200`, reports a successful bet, and returns `balance: -0.01`. An immediate balance read confirms the negative value is persisted.

### Business impact

The backend permits customers to wager funds they do not have, creating direct financial exposure and serious transaction-integrity and regulatory risk. UI validation does not protect direct API consumers or bypassed clients.

### Evidence

- `evidence/api-responses.md#tp-03---insufficient-balance`

## BUG-009 - API payout is inconsistent with the UI preview for a fractional-cent result

- **Severity:** High
- **Status:** Open
- **Found during:** TP-03 - Insufficient-balance protection
- **Affected endpoint:** `POST /api/place-bet`

### Reproduction steps

1. Select odds of `1.60` and enter a stake of EUR 20.01.
2. Record the UI potential payout.
3. Submit the equivalent request to `POST /api/place-bet` and inspect its payout value.

### Expected result

The API payout is consistent with the UI's two-decimal monetary calculation. `20.01 x 1.60 = 32.016`, displayed as EUR 32.02 by the UI.

### Actual result

The UI displays EUR 32.02, but the successful API response reports `payout: 32.01`.

### Business impact

Different product layers communicate different financial outcomes for the same stake and odds, which can cause incorrect settlement expectations and customer disputes.

### Evidence

- `evidence/TP-03-ui-insufficient-balance.png`
- `evidence/api-responses.md#tp-03---insufficient-balance`

## BUG-010 - Odds filter excludes values exactly equal to inclusive boundaries

- **Severity:** Medium
- **Status:** Open
- **Found during:** Focused exploratory testing
- **Affected area:** Odds filter

### Reproduction steps

1. Open the odds filter.
2. Enter `1.60` as both the minimum and maximum.
3. Apply the filter.
4. Compare results with matches that display odds of exactly `1.60`.
5. Repeat using the control range `1.59` to `1.61`.

### Expected result

Because the range is inclusive, matches containing odds of exactly `1.60` are returned for both ranges.

### Actual result

The exact `1.60` to `1.60` range returns no matches. The control range `1.59` to `1.61` returns Barcelona vs Sevilla and Bayern Munich vs Dortmund, both containing odds of `1.60`.

### Business impact

Customers cannot reliably filter for odds located exactly on the selected boundaries and may miss eligible betting options.

### Evidence

- `execution-results.md#exploratory-testing-notes`

## BUG-011 - Odds filter accepts an invalid range without feedback

- **Severity:** Medium
- **Status:** Open
- **Found during:** Focused exploratory testing
- **Affected area:** Odds filter

### Reproduction steps

1. Open the odds filter.
2. Enter a minimum of `5.00` and a maximum of `2.00`.
3. Observe the Apply control and validation area.
4. Click **Apply**.

### Expected result

The range is rejected, clear feedback explains that the minimum cannot exceed the maximum, and invalid criteria are not applied.

### Actual result

No validation feedback appears, Apply remains enabled, and the application applies `Odds: 5.00 - 2.00`, producing a blank match list.

### Business impact

Users receive an unexplained empty result instead of actionable validation, making the filter appear broken or the event catalog empty.

### Evidence

- `evidence/EXP-odds-invalid-range.png`
- `evidence/EXP-odds-invalid-applied.png`

## BUG-012 - Malformed JSON returns an internal server error instead of a client error

- **Severity:** Medium
- **Status:** Open
- **Found during:** Focused exploratory testing
- **Affected endpoint:** `POST /api/place-bet`

### Reproduction steps

1. Send `POST /api/place-bet` with a valid user header and `Content-Type: application/json`.
2. Use a malformed JSON body such as `{"broken":`.
3. Inspect the response.

### Expected result

The API returns HTTP `400` with the documented malformed-JSON error.

### Actual result

The API returns HTTP `500` with `internal_server_error` and **Unable to process request.**

### Business impact

A client input error is misclassified as a server failure, creating misleading monitoring signals and preventing clients from handling the error correctly.

### Evidence

- `execution-results.md#exploratory-testing-notes`

## BUG-013 - GET on the place-bet endpoint returns success instead of method not allowed

- **Severity:** Medium
- **Status:** Open
- **Found during:** Focused exploratory testing
- **Affected endpoint:** `GET /api/place-bet`

### Reproduction steps

1. Send `GET /api/place-bet` with a valid user header.
2. Inspect the response status and body.

### Expected result

The API returns HTTP `405 Method Not Allowed`.

### Actual result

The API returns HTTP `200` with an empty JSON object.

### Business impact

The endpoint violates its documented protocol contract and can cause clients, monitoring, and API conformance checks to treat an unsupported operation as successful.

### Evidence

- `execution-results.md#exploratory-testing-notes`
