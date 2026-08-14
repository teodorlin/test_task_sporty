"""Page object for the single-bet customer journey."""

from __future__ import annotations

from decimal import Decimal

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as conditions
from selenium.webdriver.support.ui import WebDriverWait


class BettingPage:
    """Provide intent-focused actions and observations for the betting page."""

    MATCH_CARDS = (By.CSS_SELECTOR, ".matchCard")
    STAKE_INPUT = (By.ID, "bet-slip-stake-input")
    PLACE_BET_BUTTON = (By.ID, "bet-slip-place-bet")
    REMOVE_ALL_BUTTON = (By.ID, "bet-slip-remove-all")
    POTENTIAL_PAYOUT = (By.ID, "bet-slip-potential-payout")
    HEADER_BALANCE = (
        By.XPATH,
        "//*[starts-with(normalize-space(), 'Balance:')]",
    )
    SUCCESS_RECEIPT = (
        By.XPATH,
        "//*[normalize-space()='Bet Placed Successfully!']"
        "/ancestor::div[.//button[normalize-space()='Close']][1]",
    )
    CLOSE_RECEIPT_BUTTON = (
        By.XPATH,
        "//*[normalize-space()='Bet Placed Successfully!']"
        "/ancestor::div[.//button[normalize-space()='Close']][1]"
        "//button[normalize-space()='Close']",
    )

    def __init__(self, driver: WebDriver, app_url: str, timeout: float = 10) -> None:
        self.driver = driver
        self.app_url = app_url
        self.wait = WebDriverWait(driver, timeout)

    def open(self) -> "BettingPage":
        self.driver.get(self.app_url)
        self.wait.until(conditions.visibility_of_element_located(self.MATCH_CARDS))
        return self

    def select_outcome(self, match_id: str, selection: str) -> "BettingPage":
        selection_name = selection.strip().upper()
        if selection_name not in {"HOME", "DRAW", "AWAY"}:
            raise ValueError(f"Unsupported selection: {selection!r}")

        outcome_button = (
            By.ID,
            f"odds-{match_id}-{selection_name.lower()}",
        )
        button = self.wait.until(conditions.element_to_be_clickable(outcome_button))
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", button
        )
        self.wait.until(conditions.element_to_be_clickable(outcome_button)).click()
        self.wait.until(conditions.visibility_of_element_located(self.STAKE_INPUT))
        return self

    def enter_stake(self, stake: Decimal | int | float | str) -> "BettingPage":
        stake_input = self.wait.until(
            conditions.element_to_be_clickable(self.STAKE_INPUT)
        )
        stake_input.clear()
        stake_input.send_keys(str(stake))
        return self

    def potential_payout_text(self) -> str:
        return self.wait.until(
            conditions.visibility_of_element_located(self.POTENTIAL_PAYOUT)
        ).text

    def header_balance_text(self) -> str:
        return self.wait.until(
            conditions.visibility_of_element_located(self.HEADER_BALANCE)
        ).text

    def place_bet(self) -> "BettingPage":
        self.wait.until(conditions.element_to_be_clickable(self.PLACE_BET_BUTTON)).click()
        return self

    def wait_for_receipt(self):
        return self.wait.until(
            conditions.visibility_of_element_located(self.SUCCESS_RECEIPT)
        )

    def receipt_text(self) -> str:
        return self.wait_for_receipt().text

    def close_receipt(self) -> "BettingPage":
        self.wait.until(
            conditions.element_to_be_clickable(self.CLOSE_RECEIPT_BUTTON)
        ).click()
        self.wait.until(conditions.invisibility_of_element_located(self.SUCCESS_RECEIPT))
        return self

    def remove_all(self) -> "BettingPage":
        self.wait.until(
            conditions.element_to_be_clickable(self.REMOVE_ALL_BUTTON)
        ).click()
        return self

    def receipt_is_visible(self) -> bool:
        try:
            self.wait.until(conditions.visibility_of_element_located(self.SUCCESS_RECEIPT))
        except TimeoutException:
            return False
        return True
