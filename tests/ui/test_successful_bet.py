"""UI automation for the critical single-bet customer journey."""

from __future__ import annotations

from datetime import date
from decimal import Decimal, ROUND_HALF_UP

import pytest

from sporty_qa.api import BettingApiClient
from sporty_qa.pages import BettingPage


@pytest.mark.ui
@pytest.mark.e2e
def test_successful_home_bet_has_consistent_receipt_and_balance(
    betting_page: BettingPage,
    api_client: BettingApiClient,
) -> None:
    """A successful bet must preserve selection, payout, and balance consistency."""
    reset_response = api_client.reset_balance()
    assert reset_response.status_code == 200, reset_response.text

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
    match = upcoming_matches[0]

    balance_response = api_client.get_balance()
    assert balance_response.status_code == 200, balance_response.text
    starting_balance = Decimal(str(balance_response.json()["balance"]))
    stake = Decimal("10.00")
    odds = Decimal(str(match["odds"]["home"]))
    expected_payout = (stake * odds).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    expected_balance = starting_balance - stake

    try:
        betting_page.open()
        betting_page.select_outcome(match["id"], "HOME")
        betting_page.enter_stake(stake)
        assert betting_page.potential_payout_text() == f"€{expected_payout:.2f}"

        betting_page.place_bet()
        receipt_text = betting_page.receipt_text()

        persisted_balance_response = api_client.get_balance()
        assert persisted_balance_response.status_code == 200
        persisted_balance = Decimal(
            str(persisted_balance_response.json()["balance"])
        )

        inconsistencies: list[str] = []
        expected_match = f"{match['homeTeam']} vs {match['awayTeam']}"
        expected_receipt_values = {
            "match": expected_match,
            "stake": f"€{stake:.2f}",
            "odds": f"{odds:.2f}",
            "payout": f"€{expected_payout:.2f}",
        }
        for field, expected_value in expected_receipt_values.items():
            if expected_value not in receipt_text:
                inconsistencies.append(
                    f"Receipt {field} should contain {expected_value!r}; "
                    f"actual receipt was {receipt_text!r}"
                )

        expected_header_balance = f"Balance: €{expected_balance:.2f}"
        actual_header_balance = betting_page.header_balance_text()
        if actual_header_balance != expected_header_balance:
            inconsistencies.append(
                f"Header balance should be {expected_header_balance!r}, "
                f"got {actual_header_balance!r}"
            )
        if persisted_balance != expected_balance:
            inconsistencies.append(
                f"Persisted balance should be {expected_balance:.2f}, "
                f"got {persisted_balance:.2f}"
            )

        assert not inconsistencies, "\n".join(inconsistencies)
    finally:
        cleanup_response = api_client.reset_balance()
        assert cleanup_response.status_code == 200, cleanup_response.text
