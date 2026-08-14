"""API automation for a high-value stake validation rule."""

from __future__ import annotations

import json
from datetime import date
from decimal import Decimal

import allure
import pytest

from sporty_qa.api import BettingApiClient


@pytest.mark.api
@allure.epic("Single bet placement")
@allure.feature("Stake validation")
@allure.story("Minimum stake")
@allure.title("API rejects a below-minimum stake without changing balance")
@allure.description(
    "Verify the API rejects numeric stake 0.99 with the documented validation "
    "contract and leaves persisted money state unchanged."
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.link(
    "https://github.com/teodorlin/test_task_sporty/blob/main/docs/test-plan.md#tp-02---stake-validation-enforces-required-and-boundary-rules",
    name="TP-02 test case",
)
def test_below_minimum_stake_is_rejected_without_balance_change(
    api_client: BettingApiClient,
) -> None:
    """A EUR 0.99 stake must be rejected and leave money state untouched."""
    with allure.step("Select the earliest future match from the API"):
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

    with allure.step("Record persisted balance before the invalid request"):
        balance_before_response = api_client.get_balance()
        assert balance_before_response.status_code == 200, balance_before_response.text
        balance_before = Decimal(str(balance_before_response.json()["balance"]))

    with allure.step("Submit numeric stake 0.99 for HOME"):
        response = api_client.place_bet(
            match_id=upcoming_matches[0]["id"],
            selection="HOME",
            stake=0.99,
        )
        allure.attach(
            json.dumps(response.json(), indent=2),
            name="Validation response",
            attachment_type=allure.attachment_type.JSON,
        )

    with allure.step("Verify the minimum-stake error contract"):
        assert response.status_code == 422, response.text
        assert response.json() == {
            "error": "invalid_stake_min",
            "message": "Stake must be at least 1.00.",
        }

    with allure.step("Verify persisted balance did not change"):
        balance_after_response = api_client.get_balance()
        assert balance_after_response.status_code == 200, balance_after_response.text
        balance_after = Decimal(str(balance_after_response.json()["balance"]))
        assert balance_after == balance_before
