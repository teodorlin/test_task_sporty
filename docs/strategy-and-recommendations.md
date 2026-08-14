# Strategy and Recommendations

## Quality strategy

The approach is risk-based and deliberately combines API, UI, and exploratory testing. The core risk is not whether a customer can click a button; it is whether the selected event, stake, payout, currency, receipt, and persisted balance remain consistent through the complete transaction.

The test design therefore emphasizes:

- Financial integrity before cosmetic behavior.
- Server-side enforcement of every money-related business rule.
- Cross-layer checks between the UI preview, placement response, receipt, and persisted balance.
- Known-state setup and post-test cleanup for balance-changing tests.
- Focused UI automation, with broader validation placed at the faster API layer.
- Separate reporting of confirmed defects and unresolved specification questions.

The six manual scenarios cover the core journey, stake boundaries, insufficient funds, selection management, failure recovery, and filtering. Focused exploratory and protocol checks supplement those scenarios where scripted cases would be too narrow.

## Automation selection rationale

### Critical UI end-to-end journey

`test_successful_home_bet_has_consistent_receipt_and_balance` automates the highest-value customer journey: choose a future match, select HOME, enter a valid stake, verify the preview, place the bet, inspect the receipt, and compare the displayed and persisted balances.

This journey was selected because it crosses every component that can introduce financial inconsistency:

- Match and odds presentation
- Bet-slip state
- Payout calculation
- Placement request
- Transaction receipt
- Client-side balance refresh
- Persisted API balance

The test derives its match and odds from live API data instead of hard-coding a fixture that may expire. It also aggregates receipt and balance inconsistencies so one bad receipt field does not hide another. The final execution reproduced BUG-003, BUG-004, and BUG-006. The failure is intentionally retained as a release signal rather than weakened or marked as an expected pass.

### API minimum-stake business rule

`test_below_minimum_stake_is_rejected_without_balance_change` verifies that a numeric EUR 0.99 stake returns the specified `422` validation response and does not mutate the balance.

This rule belongs at the API layer because:

- It must remain enforced even if UI validation is bypassed.
- The response contract and exact error classification can be asserted directly.
- The check is faster and less fragile than a browser equivalent.
- Comparing balance before and after validates the important non-mutation guarantee.

The test passed during final execution.

## State and test-data strategy

- The assigned user ID is injected through `QAE_USER_ID`; it is never stored in source control.
- Tests discover a future match at runtime and do not depend on a fixed event remaining upcoming.
- Balance-changing automation reads persisted balance independently rather than trusting the reset response, because BUG-002 makes that response unreliable.
- The UI test performs cleanup in a `finally` block so a failed assertion does not skip state restoration.
- Financial expectations use `Decimal` and explicit two-decimal rounding rather than binary floating-point arithmetic.
- API validation verifies both the immediate response and the persisted state after the request.

For a shared test environment, each CI worker should receive a unique user or wallet. A reset endpoint alone is not sufficient for parallel execution because tests could otherwise change the same balance concurrently.

## Manual and exploratory coverage

The following areas remain primarily manual in this time-boxed submission:

- Selection replacement and both removal controls
- Date and odds filter interaction and visual feedback
- Error-modal Close, top-right X, and Rebet behavior
- Repeated submission under delayed or failed network conditions
- Receipt-close behavior and general interaction quality
- Visual layout, wording, and usability observations

These areas benefit from human observation or require controlled fault injection that the current environment does not expose reliably. They are still documented in the test plan and execution results; “manual” does not mean omitted.

The focused API exploration covered authentication, malformed and non-object bodies, unsupported methods, invalid selection, stake type/precision/boundaries, insufficient funds, and persisted-state consistency. These checks are good candidates for the next automation increment because they are deterministic and inexpensive.

## Release recommendation

The current build should not be released to production. Critical transaction and financial safeguards are inconsistent across layers.

### Immediate release blockers

- **BUG-008:** Enforce available-balance validation atomically on the server before creating a bet. A negative persisted balance must be impossible, including under concurrent requests.
- **BUG-003 and BUG-009:** Define one monetary rounding rule and calculate payout in one authoritative domain service. The preview, API response, receipt, and settlement data must use the same result.
- **BUG-006:** Update or refetch the balance after a successful transaction so every displayed balance matches persisted state.

### High-priority consistency fixes

- **BUG-002:** Make reset state deterministic and ensure the response reflects the value actually persisted.
- **BUG-004:** Preserve canonical home/away ordering in the receipt and make the selected outcome unambiguous.
- **BUG-005:** Return EUR consistently across balance and placement contracts.
- **BUG-001:** Return or display only events that meet the agreed definition of upcoming.

### Secondary fixes

- Add the available balance to the active bet slip as specified: BUG-007.
- Make odds boundaries inclusive and reject invalid minimum/maximum ranges with useful feedback: BUG-010 and BUG-011.
- Return appropriate client and method errors for malformed JSON and unsupported HTTP methods: BUG-012 and BUG-013.

After these fixes, rerun TP-01 through TP-03 and the complete automated suite first, followed by focused regression of filtering, selection state, reset behavior, and API error contracts.

## Scaling the automation

### Near-term suite growth

Add API tests before adding more browser tests:

1. Minimum, maximum, precision, missing, and invalid-type stake validation.
2. Insufficient-funds and exact-balance behavior.
3. Valid HOME, DRAW, and AWAY placement contracts.
4. Currency, payout rounding, and persisted-balance consistency.
5. Authentication, invalid selection, malformed body, and HTTP-method behavior.
6. Reset idempotency and response-versus-persisted-state consistency.

Add UI tests only for distinct customer risks, such as insufficient-balance messaging, selection replacement, filter boundaries, and error recovery. Avoid reproducing the entire API validation matrix through Selenium.

### CI execution model

- Run compilation and API tests on every pull request.
- Run the critical Chrome UI journey on every pull request once the known defects are fixed.
- Run the broader UI regression on a schedule and before release.
- Keep failed screenshots as CI artifacts, not committed repository output.
- Publish JUnit XML so failures and trends are visible in the CI system.
- Use test markers to separate `api`, `ui`, and `e2e` stages.
- Do not retry assertion failures automatically. Retry only clearly classified infrastructure failures, and preserve the original attempt.

The current product failure should remain visible in CI. Marking it `xfail` or changing expected values to match defective behavior would conceal release risk.

### Cross-browser and non-functional coverage

Chrome is sufficient for the stated take-home scope. In a production roadmap, add Edge and Firefox to scheduled runs after the functional suite is stable. Add targeted accessibility, responsive-layout, performance, security, and concurrency testing based on supported platforms and traffic expectations.

## Product testability and observability recommendations

- Retain and document stable element IDs for match cards, outcome buttons, bet-slip controls, totals, balances, and modal actions.
- Provide deterministic test-data setup that returns the exact persisted user, balance, and event state.
- Support an injectable clock or seeded relative dates so upcoming/past behavior does not decay over time.
- Return a correlation ID for placement requests and include it in server logs and the client receipt.
- Emit structured logs for validation outcome, selected odds, stake, calculated payout, balance before, and balance after. Sensitive values should follow the organization’s logging policy.
- Publish and validate an OpenAPI contract in CI, including allowed methods and consistent error schemas.
- Centralize currency and money calculations in the backend and return authoritative formatted values or minor currency units.
- Protect placement with transactional balance checks and an idempotency key to prevent duplicate bets during retries.

## Exit criteria for release

A corrected build should meet all of the following before release:

- No open Critical or High defects in bet placement, payout, or balance handling.
- TP-01, TP-02, and TP-03 pass against a deterministic baseline.
- Both submitted automated tests pass without retries or adjusted expectations.
- UI preview, API response, receipt, and persisted state agree on match, selection, odds, stake, payout, currency, and balance.
- Invalid and over-balance requests never create a bet or mutate the balance.
- Reset behavior is repeatable and independently verified.
- Focused regression confirms no new failures in selection management, filtering, and API error handling.

## Specification clarifications

These questions should be resolved with product and engineering rather than inferred from implementation behavior:

- Confirm whether the minimum valid stake is EUR 1.00 or EUR 1.01. The business-rule table, required UI message, and OpenAPI schema support EUR 1.00, while one validation row states EUR 1.01. This submission uses EUR 1.00.
- Define the timezone and boundary for classifying an event as past, today, or upcoming.
- Define the authoritative payout rounding mode and when rounding occurs.
- Confirm whether `GET /api/matches` should return only upcoming matches or whether the UI is responsible for excluding past events.
- Define the source of truth and exact initial balance for reset operations.
- Define retry and idempotency behavior for Rebet and repeated Place Bet actions after network or server failures.
