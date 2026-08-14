"""API automation for a high-value stake validation rule."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from sporty_qa.api import BettingApiClient


@pytest.mark.api
def test_below_minimum_stake_is_rejected_without_balance_change(
    api_client: BettingApiClient,
) -> None:
    """A EUR 0.99 stake must be rejected and leave money state untouched."""
    matches_response = api_client.get_matches()
    assert matches_response.status_code == 200, matches_response.text
    upcoming_matches = sorted(
        (
            match
            for match in matches_response.json()
            if date.fromisoformat(match["kickoffDate"]) > date.today()
        ),
        key=lambda match: match["kickoffDate"],
    )
    assert upcoming_matches, "The API returned no future match usable by the test"

    balance_before_response = api_client.get_balance()
    assert balance_before_response.status_code == 200, balance_before_response.text
    balance_before = Decimal(str(balance_before_response.json()["balance"]))

    response = api_client.place_bet(
        match_id=upcoming_matches[0]["id"],
        selection="HOME",
        stake=0.99,
    )

    balance_after_response = api_client.get_balance()
    assert balance_after_response.status_code == 200, balance_after_response.text
    balance_after = Decimal(str(balance_after_response.json()["balance"]))

    assert response.status_code == 422, response.text
    assert response.json() == {
        "error": "invalid_stake_min",
        "message": "Stake must be at least 1.00.",
    }
    assert balance_after == balance_before
