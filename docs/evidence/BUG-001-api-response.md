# BUG-001 API Evidence

- Observation date: August 14, 2026
- Endpoint: `GET /api/matches`
- Response status: `200 OK`
- Returned match count: 103
- Candidate user context: valid; value omitted from evidence

Representative returned event:

```json
{
  "id": "premier-league-manutd-chelsea",
  "competition": "Premier League",
  "kickoffDate": "2026-02-27",
  "homeTeam": "Manchester Utd",
  "awayTeam": "Chelsea",
  "odds": {
    "home": 2.45,
    "draw": 3.1,
    "away": 2.8
  }
}
```

The event date is earlier than the observation date even though the feature specification limits the product to upcoming, pre-match events.
