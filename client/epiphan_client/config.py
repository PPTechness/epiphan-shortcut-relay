from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import ParseResult, urlparse

VALID_INDICATOR_DRIVERS = {"auto", "busylight_core", "command", "http"}


def default_config_path() -> Path:
    program_data = os.environ.get("PROGRAMDATA", r"C:\ProgramData")
    return Path(program_data) / "QUB" / "EpiphanShortcuts" / "client.toml"


@dataclass(frozen=True)
class IndicatorConfig:
    enabled: bool = True
    driver: str = "busylight_core"
    blink_on_change: bool = True
    http_url: str | None = None
    command: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class ClientConfig:
    relay_url: str
    request_timeout_seconds: float = 5.0
    verify_tls: bool = True
    client_cert_path: str | None = None
    client_key_path: str | None = None
    hotkey_debounce_ms: int = 750
    indicator: IndicatorConfig = field(default_factory=IndicatorConfig)

    @classmethod
    def load(cls, path: Path | None = None) -> "ClientConfig":
        config_path = path or Path(os.environ.get("QUB_EPIPHAN_CLIENT_CONFIG") or default_config_path())
        if not config_path.exists():
            raise FileNotFoundError(f"Client configuration file was not found: {config_path}")
        raw_config = config_path.read_bytes()
        if raw_config.startswith(b"\xef\xbb\xbf"):
            raw_config = raw_config[3:]
        data = tomllib.loads(raw_config.decode("utf-8"))
        return cls.from_mapping(data)

    @classmethod
    def from_mapping(cls, data: dict[str, Any]) -> "ClientConfig":
        relay_url = str(data.get("relay_url", "")).strip().rstrip("/")
        parsed = urlparse(relay_url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError("relay_url must be an absolute HTTP or HTTPS URL")
        if parsed.scheme != "https" and not _is_local_http_relay(parsed):
            raise ValueError("relay_url must use HTTPS unless it points to localhost for development")

        cert_path = _empty_to_none(data.get("client_cert_path"))
        key_path = _empty_to_none(data.get("client_key_path"))
        if bool(cert_path) ^ bool(key_path):
            raise ValueError("client_cert_path and client_key_path must be supplied together")

        indicator_data = data.get("indicator", {})
        if not isinstance(indicator_data, dict):
            raise ValueError("[indicator] must be a TOML table")

        request_timeout_seconds = float(data.get("request_timeout_seconds", 5.0))
        if request_timeout_seconds <= 0:
            raise ValueError("request_timeout_seconds must be greater than zero")
        if request_timeout_seconds > 30:
            raise ValueError("request_timeout_seconds must not exceed 30 seconds")

        hotkey_debounce_ms = int(data.get("hotkey_debounce_ms", 750))
        if hotkey_debounce_ms <= 0:
            raise ValueError("hotkey_debounce_ms must be greater than zero")
        if hotkey_debounce_ms < 100:
            raise ValueError("hotkey_debounce_ms must be at least 100")
        if hotkey_debounce_ms > 10000:
            raise ValueError("hotkey_debounce_ms must not exceed 10000")

        driver = str(indicator_data.get("driver", "busylight_core")).strip().lower()
        if driver not in VALID_INDICATOR_DRIVERS:
            raise ValueError(f"indicator.driver must be one of: {', '.join(sorted(VALID_INDICATOR_DRIVERS))}")

        http_url = _empty_to_none(indicator_data.get("http_url"))
        command = _command_to_list(indicator_data.get("command"))
        if driver == "http" and not http_url:
            raise ValueError("indicator.http_url is required when indicator.driver is 'http'")
        if driver == "command" and not command:
            raise ValueError("indicator.command is required when indicator.driver is 'command'")

        return cls(
            relay_url=relay_url,
            request_timeout_seconds=request_timeout_seconds,
            verify_tls=_bool_value(data.get("verify_tls", True), "verify_tls"),
            client_cert_path=cert_path,
            client_key_path=key_path,
            hotkey_debounce_ms=hotkey_debounce_ms,
            indicator=IndicatorConfig(
                enabled=_bool_value(indicator_data.get("enabled", True), "indicator.enabled"),
                driver=driver,
                blink_on_change=_bool_value(indicator_data.get("blink_on_change", True), "indicator.blink_on_change"),
                http_url=http_url,
                command=command,
            ),
        )


def _empty_to_none(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _command_to_list(value: Any) -> list[str]:
    if value in (None, ""):
        return []
    if isinstance(value, list) and all(isinstance(item, str) for item in value):
        return value
    raise ValueError("indicator.command must be a TOML string array")


def _bool_value(value: Any, field_name: str) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in {"true", "1", "yes"}:
            return True
        if lowered in {"false", "0", "no"}:
            return False
    raise ValueError(f"{field_name} must be true or false")


def _is_local_http_relay(parsed: ParseResult) -> bool:
    return parsed.hostname in {"localhost", "127.0.0.1", "::1"}
