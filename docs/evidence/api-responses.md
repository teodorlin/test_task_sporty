# Consolidated API Evidence

Sanitized observations from August 14, 2026. Every request used a valid candidate context supplied at runtime; the identifier is omitted.

## BUG-001 - Past event returned

`GET /api/matches` returned `200 OK` with 103 matches. One representative event was already in the past:

```json
{
  "id": "premier-league-manutd-chelsea",
  "competition": "Premier League",
  "kickoffDate": "2026-02-27",
  "homeTeam": "Manchester Utd",
  "awayTeam": "Chelsea",
  "odds": {"home": 2.45, "draw": 3.1, "away": 2.8}
}
```

The observation date was August 14, 2026, while the specification limits the product to upcoming pre-match events.

## BUG-002 - Reset response differs from persisted balance

`POST /api/reset-balance` returned `200 OK`:

```json
{
  "message": "Balance reset successfully",
  "balance": 125.5,
  "currency": "EUR"
}
```

An immediate `GET /api/balance` using the same context returned:

```json
{
  "balance": 120,
  "currency": "EUR"
}
```

The response and persisted state differ by EUR 5.50.

## TP-01 - Successful placement response

A EUR 10.00 HOME bet initiated through the UI returned `200 OK`:

```json
{
  "message": "Bet placed successfully",
  "matchId": "bundesliga-bayern-dortmund-2026-08-17",
  "selection": "HOME",
  "stake": 10,
  "odds": 1.6,
  "payout": 16,
  "balance": 110,
  "currency": "USD"
}
```

An immediate independent balance read returned EUR 110.00 in EUR. This supports the persisted deduction and the incorrect response currency tracked as BUG-005.

## TP-02 - Stake validation

The UI rejected blank, non-numeric, below-minimum, excessive-precision, and above-maximum inputs. EUR 1.00 and EUR 100.00 were accepted. The persisted balance remained EUR 120.00.

Equivalent API results for a valid future HOME selection were:

- Missing stake: `422`, `invalid_stake_type`
- Non-numeric `"abc"`: `422`, `invalid_stake_type`
- Below minimum `0.99`: `422`, `invalid_stake_min`
- Excessive precision `1.001`: `422`, `invalid_stake_precision`
- Above maximum `100.01`: `422`, `invalid_stake_max`

No invalid request changed persisted financial state. The corresponding UI states are retained as `TP-02-ui-minimum.png`, `TP-02-ui-precision.png`, and `TP-02-ui-maximum.png`.

## TP-03 - Insufficient balance

A valid EUR 100.00 setup bet reduced the independently verified persisted balance from EUR 120.00 to EUR 20.00.

The API then accepted a EUR 20.01 stake with `200 OK`:

```json
{
  "message": "Bet placed successfully",
  "matchId": "bundesliga-bayern-dortmund-2026-08-17",
  "selection": "HOME",
  "stake": 20.01,
  "odds": 1.6,
  "payout": 32.01,
  "balance": -0.01,
  "currency": "USD"
}
```

An immediate balance read confirmed that EUR -0.01 was persisted. Cleanup restored the independently verified EUR 120.00 baseline.
