# Specification Questions and Potential Issues

These items require product or engineering clarification. They are kept separate from confirmed defects so uncertain expectations are not reported as application failures.

## PI-001 - Minimum stake contradiction

One validation row states EUR 1.01, while the business-rule table, required UI copy, and API schema support EUR 1.00. Testing currently treats EUR 1.00 as valid.

## PI-002 - Event-date boundary

The timezone and exact boundary for classifying an event as past, today, or upcoming are not defined. These rules should identify the authoritative timezone and whether date-only values represent local or UTC time.

## PI-003 - Match filtering ownership

Confirm whether `GET /api/matches` must return only upcoming events or whether the UI is responsible for filtering historical inventory. The product requirement describes upcoming pre-match events but does not clearly assign responsibility.

## PI-004 - Payout rounding

Define the authoritative rounding mode, the stage at which rounding occurs, and whether payout calculations use decimal currency units or minor units.

## PI-005 - Reset balance source of truth

Define the exact configured reset balance and whether the reset response or the subsequent persisted balance read is authoritative.

## PI-006 - Retry and idempotency

Define how **Rebet**, repeated clicks, concurrent requests, and requests retried after uncertain network outcomes should be identified and deduplicated.
