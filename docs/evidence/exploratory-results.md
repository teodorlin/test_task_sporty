# Focused Exploratory Testing Results

- Execution date: August 14, 2026
- Browser: Desktop Google Chrome 151.0.7922.109
- Candidate user context: valid; value omitted from evidence

## Selection and removal

- Selecting Bayern Munich vs Dortmund HOME populated one selection at odds of 1.60.
- Selecting Lyon vs Marseille DRAW replaced the previous selection and populated odds of 3.25.
- Only the replacement button remained selected.
- The per-selection remove control cleared selection and stake.
- Remove All cleared selection and a populated EUR 5.00 stake.
- Result: Pass.

## Date filter

- Single date August 17, 2026 returned only Bayern Munich vs Dortmund on the selected boundary.
- Inclusive range August 17 to August 20, 2026 returned both boundary matches: Bayern Munich vs Dortmund and Lyon vs Marseille.
- Result: Pass for the sampled single-date and inclusive-range checks.

## Odds filter

- Exact inclusive range `1.60` to `1.60` returned no matches.
- Control range `1.59` to `1.61` returned Barcelona vs Sevilla and Bayern Munich vs Dortmund, both containing odds of exactly `1.60`.
- Result: Fail; BUG-010.
- Invalid range `5.00` to `2.00` produced no validation feedback and Apply remained enabled.
- Applying the invalid range displayed `Odds: 5.00 - 2.00` and an empty match list.
- Result: Fail; BUG-011.

## Receipt Close

- A valid EUR 1.00 bet produced a success receipt.
- Clicking Close hid the modal and returned to an empty bet slip.
- The API persisted EUR 119.00 while the UI remained at EUR 120.00, consistent with the already reported BUG-006.
- Result: Pass for Close behavior; no duplicate defect filed.

## Error-modal actions and repeated submission

- Controlled-failure sessions were attempted with the placement API intercepted locally.
- The application's long failure simulation exceeded the exploratory execution window before the modal actions could be observed reliably.
- Result: Inconclusive. No product defect was inferred. Rebet, Close, top-right X, and repeated-submit behavior should be retested with an environment-level failure trigger.

## API protocol and validation

- Missing `x-user-id` on `GET /api/matches`: `401`, `missing_user_id` - Pass.
- Malformed JSON on `POST /api/place-bet`: `500`, `internal_server_error` - Fail; BUG-012.
- Non-object JSON array on `POST /api/place-bet`: `400`, `invalid_request` - Pass.
- `GET /api/place-bet`: `200` with `{}` - Fail; BUG-013.
- `POST /api/matches`: `405`, `method_not_allowed` - Pass.
- Invalid selection: `422`, `invalid_selection` - Pass.
- Persisted balance remained EUR 119.00 throughout the non-mutating protocol checks.

## Cleanup

- The reset endpoint was called after exploratory testing.
- Persisted balance returned to the known EUR 120.00 baseline.
- The reset response again incorrectly reported EUR 125.50, consistent with BUG-002.
