# TP-03 API Evidence

- Execution date: August 14, 2026
- Candidate user context: valid; value omitted from evidence

## Low-balance setup

A valid EUR 100.00 setup bet was placed from the observed EUR 120.00 baseline.

```json
{
  "status": 200,
  "body": {
    "message": "Bet placed successfully",
    "matchId": "bundesliga-bayern-dortmund-2026-08-17",
    "selection": "HOME",
    "stake": 100,
    "odds": 1.6,
    "payout": 160,
    "balance": 20,
    "currency": "USD"
  }
}
```

An immediate `GET /api/balance` confirmed a persisted balance of EUR 20.00. The incorrect `USD` response currency is already tracked as BUG-005.

## Insufficient-balance attempt

The API was called with the same valid match and selection and a stake of EUR 20.01.

```json
{
  "status": 200,
  "body": {
    "message": "Bet placed successfully",
    "matchId": "bundesliga-bayern-dortmund-2026-08-17",
    "selection": "HOME",
    "stake": 20.01,
    "odds": 1.6,
    "payout": 32.01,
    "balance": -0.01,
    "currency": "USD"
  }
}
```

An immediate `GET /api/balance` confirmed that `-0.01 EUR` was persisted.

## Cleanup

The reset endpoint was called immediately after the negative-balance observation. The independently verified persisted balance returned to the known EUR 120.00 baseline, while the reset response again incorrectly reported EUR 125.50 as tracked in BUG-002.
