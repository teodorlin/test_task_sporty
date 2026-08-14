"""UI automation for the critical single-bet customer journey."""

from __future__ import annotations

import json
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import allure
import pytest

from sporty_qa.api import BettingApiClient
from sporty_qa.pages import BettingPage


@pytest.mark.ui
@pytest.mark.e2e
@allure.epic("Single bet placement")
@allure.feature("Successful bet")
@allure.story("Receipt and balance consistency")
@allure.title("UI successful HOME bet keeps receipt and balance consistent")
@allure.description(
    "Exercise the critical customer journey and compare the preview, receipt, "
    "displayed balance, and independently persisted API balance."
)
@allure.severity(allure.severity_level.BLOCKER)
@allure.link(
    "https://github.com/teodorlin/test_task_sporty/blob/main/docs/test-plan.md#tp-01---successful-placement-preserves-transaction-consistency",
    name="TP-01 test case",
)
@allure.issue(
    "https://github.com/teodorlin/test_task_sporty/blob/main/docs/bug-reports.md#bug-003---success-receipt-displays-an-incorrect-potential-payout",
    name="BUG-003",
)
@allure.issue(
    "https://github.com/teodorlin/test_task_sporty/blob/main/docs/bug-reports.md#bug-004---success-receipt-reverses-the-home-and-away-teams",
    name="BUG-004",
)
@allure.issue(
    "https://github.com/teodorlin/test_task_sporty/blob/main/docs/bug-reports.md#bug-006---displayed-balances-remain-stale-after-successful-bet-placement",
    name="BUG-006",
)
def test_successful_home_bet_has_consistent_receipt_and_balance(
    betting_page: BettingPage,
    api_client: BettingApiClient,
) -> None:
    """A successful bet must preserve selection, payout, and balance consistency."""
    with allure.step("Reset state and independently read persisted balance"):
        reset_response = api_client.reset_balance()
        assert reset_response.status_code == 200, reset_response.text
        balance_response = api_client.get_balance()
        assert balance_response.status_code == 200, balance_response.text
        starting_balance = Decimal(str(balance_response.json()["balance"]))

    with allure.step("Select the earliest future match and calculate expectations"):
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
        stake = Decimal("10.00")
        odds = Decimal(str(match["odds"]["home"]))
        expected_payout = (stake * odds).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        expected_balance = starting_balance - stake

    try:
        with allure.step("Select HOME, enter EUR 10.00, and verify payout preview"):
            betting_page.open()
            betting_page.select_outcome(match["id"], "HOME")
            betting_page.enter_stake(stake)
            assert betting_page.potential_payout_text() == f"€{expected_payout:.2f}"

        with allure.step("Place the bet and capture the success receipt"):
            betting_page.place_bet()
            receipt_text = betting_page.receipt_text()
            allure.attach(
                receipt_text,
                name="Success receipt text",
                attachment_type=allure.attachment_type.TEXT,
            )

        with allure.step("Compare receipt, displayed balance, and persisted balance"):
            persisted_balance_response = api_client.get_balance()
            assert persisted_balance_response.status_code == 200
            persisted_payload = persisted_balance_response.json()
            persisted_balance = Decimal(str(persisted_payload["balance"]))
            allure.attach(
                json.dumps(persisted_payload, indent=2),
                name="Persisted balance after placement",
                attachment_type=allure.attachment_type.JSON,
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

            assert not inconsistencies, (
                "Known product defects: BUG-003, BUG-004, BUG-006\n"
                + "\n".join(inconsistencies)
            )
    finally:
        with allure.step("Restore test balance"):
            cleanup_response = api_client.reset_balance()
            assert cleanup_response.status_code == 200, cleanup_response.text
