# BUG-002 API Evidence

- Observation date: August 14, 2026
- Candidate user context: valid; value omitted from evidence

## Reset response

- Request: `POST /api/reset-balance`
- Response status: `200 OK`

```json
{
  "message": "Balance reset successfully",
  "balance": 125.5,
  "currency": "EUR"
}
```

## Persisted state check

- Request: `GET /api/balance`
- Performed immediately after the reset using the same user context
- Response status: `200 OK`

```json
{
  "balance": 120,
  "currency": "EUR"
}
```

The response and persisted state differ by EUR 5.50, contrary to the reset-balance consistency requirement.
