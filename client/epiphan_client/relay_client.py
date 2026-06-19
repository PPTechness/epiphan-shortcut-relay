from __future__ import annotations

import socket
import uuid
from dataclasses import dataclass
from typing import Any

import requests

from .config import ClientConfig

VALID_TRIGGER_ACTIONS = {"f9", "f10"}


@dataclass(frozen=True)
class TriggerResult:
    ok: bool
    message: str
    correlation_id: str | None = None
    effective_action: str | None = None
    error: str | None = None


class RelayClient:
    def __init__(self, config: ClientConfig) -> None:
        self.config = config
        self.session = requests.Session()
        self.computer_name = socket.gethostname().strip().upper()

    def trigger(self, action: str) -> TriggerResult:
        if action not in VALID_TRIGGER_ACTIONS:
            return TriggerResult(False, f"Unsupported shortcut action: {action}", error="invalid_action")

        correlation_id = str(uuid.uuid4())
        try:
            response = self.session.post(
                f"{self.config.relay_url}/trigger",
                params={"computer_name": self.computer_name, "action": action},
                headers={"X-Correlation-ID": correlation_id},
                timeout=self.config.request_timeout_seconds,
                verify=self.config.verify_tls,
                cert=self._client_cert(),
            )
            status_code = getattr(response, "status_code", 0)
            reason = getattr(response, "reason", "")
            payload_object = response.json()
            if not isinstance(payload_object, dict):
                return TriggerResult(
                    False,
                    f"Relay returned HTTP {status_code} with an unexpected JSON shape.",
                    correlation_id=correlation_id,
                    error="relay_invalid",
                )
            payload: dict[str, Any] = payload_object
            fallback_message = f"Relay returned HTTP {status_code}: {reason}" if status_code >= 400 else reason
            return TriggerResult(
                ok=bool(payload.get("ok")),
                message=str(payload.get("message") or fallback_message),
                correlation_id=str(payload.get("correlation_id") or correlation_id),
                effective_action=_string_or_none(payload.get("effective_action")),
                error=_string_or_none(payload.get("error")),
            )
        except requests.RequestException as exc:
            return TriggerResult(
                False,
                f"Relay request failed: {exc}",
                correlation_id=correlation_id,
                error="relay_unreachable",
            )
        except ValueError:
            return TriggerResult(
                False,
                "Relay returned a response that was not valid JSON.",
                correlation_id=correlation_id,
                error="relay_invalid",
            )

    def _client_cert(self) -> tuple[str, str] | None:
        if self.config.client_cert_path and self.config.client_key_path:
            return (self.config.client_cert_path, self.config.client_key_path)
        return None


def _string_or_none(value: Any) -> str | None:
    if value is None:
        return None
    return str(value)
