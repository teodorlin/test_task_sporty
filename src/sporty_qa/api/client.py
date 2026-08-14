"""Thin HTTP client that keeps transport concerns out of test assertions."""

from __future__ import annotations

from typing import Any

import requests


class BettingApiClient:
    """Expose assignment endpoints while returning raw responses to tests."""

    def __init__(self, base_url: str, user_id: str, timeout: float = 10.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Accept": "application/json",
                "Content-Type": "application/json",
                "x-user-id": user_id,
            }
        )

    def get_matches(self) -> requests.Response:
        return self._request("GET", "/api/matches")

    def get_balance(self) -> requests.Response:
        return self._request("GET", "/api/balance")

    def place_bet(
        self, match_id: str, selection: str, stake: int | float | str
    ) -> requests.Response:
        return self._request(
            "POST",
            "/api/place-bet",
            json={
                "matchId": match_id,
                "selection": selection,
                "stake": stake,
            },
        )

    def reset_balance(self) -> requests.Response:
        return self._request("POST", "/api/reset-balance")

    def _request(
        self, method: str, path: str, **kwargs: Any
    ) -> requests.Response:
        return self.session.request(
            method,
            f"{self.base_url}{path}",
            timeout=self.timeout,
            **kwargs,
        )

    def close(self) -> None:
        self.session.close()

    def __enter__(self) -> "BettingApiClient":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()
