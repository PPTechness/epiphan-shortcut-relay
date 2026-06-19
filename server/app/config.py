from __future__ import annotations

import ipaddress
from functools import lru_cache
from typing import Any

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings loaded from environment variables or a .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "QUB Epiphan Shortcut Relay"
    database_url: str = "sqlite:///./data/relay.db"
    log_level: str = "INFO"

    epiphan_username: str = "operator"
    epiphan_password: SecretStr = Field(default_factory=lambda: SecretStr(""))
    epiphan_use_https: bool = False
    epiphan_verify_tls: bool = False
    epiphan_timeout_seconds: float = 5.0

    event_lookahead_seconds: int = 30 * 60
    event_start_grace_seconds: int = 5 * 60
    event_query_limit: int = 50

    require_mtls: bool = True
    mtls_verify_header: str = "X-SSL-Client-Verify"
    mtls_subject_header: str = "X-SSL-Client-Subject-DN"
    mtls_serial_header: str = "X-SSL-Client-Serial"
    mtls_success_value: str = "SUCCESS"
    trusted_proxy_cidrs: str = ""

    @field_validator("database_url")
    @classmethod
    def validate_database_url(cls, value: str) -> str:
        if not value:
            raise ValueError("DATABASE_URL must not be empty")
        return value

    @field_validator("epiphan_timeout_seconds")
    @classmethod
    def validate_timeout(cls, value: float) -> float:
        if value <= 0:
            raise ValueError("EPIPHAN_TIMEOUT_SECONDS must be greater than zero")
        return value

    @field_validator("event_lookahead_seconds", "event_query_limit")
    @classmethod
    def validate_positive_int(cls, value: int) -> int:
        if value <= 0:
            raise ValueError("event settings must be greater than zero")
        return value

    @field_validator("event_start_grace_seconds")
    @classmethod
    def validate_non_negative_int(cls, value: int) -> int:
        if value < 0:
            raise ValueError("EVENT_START_GRACE_SECONDS must not be negative")
        return value

    @field_validator("trusted_proxy_cidrs", mode="before")
    @classmethod
    def normalise_proxy_cidrs(cls, value: Any) -> str:
        if value in (None, ""):
            return ""
        if isinstance(value, str):
            return value
        if isinstance(value, list):
            return ",".join(str(item) for item in value)
        raise ValueError("TRUSTED_PROXY_CIDRS must be a comma-separated string or list")

    @field_validator("trusted_proxy_cidrs")
    @classmethod
    def validate_proxy_cidrs(cls, value: str) -> str:
        for item in _split_csv(value):
            try:
                ipaddress.ip_network(item, strict=False)
            except ValueError as exc:
                raise ValueError(f"Invalid trusted proxy CIDR: {item}") from exc
        return value

    @property
    def epiphan_password_value(self) -> str:
        return self.epiphan_password.get_secret_value()

    @property
    def trusted_proxy_cidr_list(self) -> list[str]:
        return _split_csv(self.trusted_proxy_cidrs)


@lru_cache
def get_settings() -> Settings:
    return Settings()


def _split_csv(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]
