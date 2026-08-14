"""Shared pytest fixtures and failure diagnostics."""

from __future__ import annotations

from pathlib import Path
from typing import Iterator

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.remote.webdriver import WebDriver

from sporty_qa.api import BettingApiClient
from sporty_qa.config import ConfigurationError, Settings
from sporty_qa.pages import BettingPage


ARTIFACT_DIR = Path("artifacts/screenshots")


@pytest.fixture(scope="session")
def settings() -> Settings:
    try:
        return Settings.from_env()
    except ConfigurationError as error:
        raise pytest.UsageError(str(error)) from error


@pytest.fixture
def api_client(settings: Settings) -> Iterator[BettingApiClient]:
    client = BettingApiClient(
        base_url=settings.base_url,
        user_id=settings.user_id,
        timeout=settings.timeout_seconds,
    )
    yield client
    client.close()


@pytest.fixture
def driver(settings: Settings, request: pytest.FixtureRequest) -> Iterator[WebDriver]:
    options = Options()
    if settings.headless:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,1200")
    options.add_argument("--disable-notifications")

    browser = webdriver.Chrome(options=options)
    browser.set_page_load_timeout(settings.timeout_seconds)
    request.node._driver = browser
    yield browser
    browser.quit()


@pytest.fixture
def betting_page(driver: WebDriver, settings: Settings) -> BettingPage:
    return BettingPage(
        driver=driver,
        app_url=settings.app_url,
        timeout=settings.timeout_seconds,
    )


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[None]):
    outcome = yield
    report = outcome.get_result()
    if report.when != "call" or not report.failed:
        return

    browser = getattr(item, "_driver", None)
    if browser is None:
        return

    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    safe_node_id = "".join(
        character if character.isalnum() or character in "-_" else "_"
        for character in item.nodeid
    )
    browser.save_screenshot(str(ARTIFACT_DIR / f"{safe_node_id}.png"))
