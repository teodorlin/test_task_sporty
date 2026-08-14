"""Runtime configuration loaded without storing candidate credentials in Git."""

from __future__ import annotations

import os
from dataclasses import dataclass
from urllib.parse import urlencode


class ConfigurationError(ValueError):
    """Raised when required runtime configuration is missing or invalid."""


def _read_bool(name: str, default: bool) -> bool:
    raw_value = os.getenv(name)
    if raw_value is None:
        return default

    normalized = raw_value.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ConfigurationError(f"{name} must be a boolean value, got {raw_value!r}")


@dataclass(frozen=True)
class Settings:
    """Configuration shared by API and browser tests."""

    user_id: str
    base_url: str = "https://qae-assignment-tau.vercel.app"
    headless: bool = True
    timeout_seconds: float = 10.0

    @classmethod
    def from_env(cls) -> "Settings":
        user_id = os.getenv("QAE_USER_ID", "").strip()
        if not user_id:
            raise ConfigurationError(
                "QAE_USER_ID is required. Set it in the process environment; "
                "do not add the assigned value to the repository."
            )

        base_url = os.getenv(
            "QAE_BASE_URL", "https://qae-assignment-tau.vercel.app"
        ).strip()
        if not base_url.startswith(("http://", "https://")):
            raise ConfigurationError("QAE_BASE_URL must be an HTTP(S) URL")

        timeout_raw = os.getenv("QAE_TIMEOUT_SECONDS", "10")
        try:
            timeout_seconds = float(timeout_raw)
        except ValueError as error:
            raise ConfigurationError(
                f"QAE_TIMEOUT_SECONDS must be numeric, got {timeout_raw!r}"
            ) from error
        if timeout_seconds <= 0:
            raise ConfigurationError("QAE_TIMEOUT_SECONDS must be greater than zero")

        return cls(
            user_id=user_id,
            base_url=base_url.rstrip("/"),
            headless=_read_bool("QAE_HEADLESS", True),
            timeout_seconds=timeout_seconds,
        )

    @property
    def app_url(self) -> str:
        return f"{self.base_url}/?{urlencode({'user-id': self.user_id})}"
