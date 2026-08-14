# TP-01 API Evidence

- Execution date: August 14, 2026
- Candidate user context: valid; value omitted from evidence
- Request: `POST /api/place-bet`, initiated through the UI
- Response status: `200 OK`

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

An immediate independent `GET /api/balance` returned:

```json
{
  "balance": 110,
  "currency": "EUR"
}
```
