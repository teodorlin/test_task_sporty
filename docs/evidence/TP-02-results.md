# TP-02 Stake Validation Evidence

- Execution date: August 14, 2026
- Browser: Desktop Google Chrome 151.0.7922.109
- Candidate user context: valid; value omitted from evidence
- Selected odds: Bayern Munich vs Dortmund, HOME at 1.60

## UI observations

- Blank stake: retained as blank; Place Bet disabled.
- `abc`: characters not retained; Place Bet disabled.
- `0.99`: retained; Place Bet disabled; **Minimum stake is EUR 1.00** shown with the euro symbol.
- `1.00`: accepted; Place Bet enabled; payout preview EUR 1.60.
- `1.01`: accepted; Place Bet enabled; payout preview EUR 1.62.
- `1.001`: third decimal not retained; resulting value `1.00`; Place Bet enabled for the normalized value.
- `10.10`: accepted; Place Bet enabled; payout preview EUR 16.16.
- `100.00`: accepted; Place Bet enabled; payout preview EUR 160.00.
- `100.01`: retained; Place Bet disabled; **Maximum stake is EUR 100.00** shown with the euro symbol.

No UI placement request was sent during these input checks.

## API observations

All requests used a valid upcoming match and HOME selection.

- Missing stake: `422`, `invalid_stake_type`, **Stake must be a valid number.**
- Non-numeric stake `"abc"`: `422`, `invalid_stake_type`, **Stake must be a valid number.**
- Below minimum `0.99`: `422`, `invalid_stake_min`, **Stake must be at least 1.00.**
- Invalid precision `1.001`: `422`, `invalid_stake_precision`, **Stake can have up to 2 decimal places.**
- Above maximum `100.01`: `422`, `invalid_stake_max`, **Stake must be at most 100.00.**

## Balance integrity

- Balance before invalid API requests: EUR 120.00
- Balance after invalid API requests: EUR 120.00
- No invalid request changed persisted financial state.

## Screenshots

- `TP-02-ui-minimum.png`
- `TP-02-ui-precision.png`
- `TP-02-ui-maximum.png`
