from __future__ import annotations

import pytest

from client.epiphan_client.config import ClientConfig


def test_client_config_accepts_dns_relay_url() -> None:
    config = ClientConfig.from_mapping(
        {
            "relay_url": "https://epiphan-relay.qub.ac.uk/",
            "client_cert_path": r"C:\certs\client.pem",
            "client_key_path": r"C:\certs\client.key",
            "indicator": {"enabled": True, "driver": "busylight_core"},
        }
    )

    assert config.relay_url == "https://epiphan-relay.qub.ac.uk"
    assert config.client_cert_path == r"C:\certs\client.pem"
    assert config.indicator.driver == "busylight_core"


def test_client_config_rejects_missing_relay_url() -> None:
    with pytest.raises(ValueError, match="relay_url"):
        ClientConfig.from_mapping({})


def test_client_config_rejects_non_local_http_relay_url() -> None:
    with pytest.raises(ValueError, match="HTTPS"):
        ClientConfig.from_mapping({"relay_url": "http://relay.example"})


def test_client_config_allows_local_http_relay_url_for_development() -> None:
    config = ClientConfig.from_mapping({"relay_url": "http://127.0.0.1:8000"})

    assert config.relay_url == "http://127.0.0.1:8000"


def test_client_config_loads_windows_powershell_utf8_bom(tmp_path) -> None:
    config_path = tmp_path / "client.toml"
    config_path.write_bytes(b"\xef\xbb\xbfrelay_url = \"https://relay.example\"\n")

    config = ClientConfig.load(config_path)

    assert config.relay_url == "https://relay.example"


def test_client_config_requires_cert_and_key_together() -> None:
    with pytest.raises(ValueError, match="client_cert_path"):
        ClientConfig.from_mapping({"relay_url": "https://relay.example", "client_cert_path": r"C:\cert.pem"})


def test_client_config_rejects_unreasonable_timeout_and_debounce() -> None:
    with pytest.raises(ValueError, match="request_timeout_seconds"):
        ClientConfig.from_mapping({"relay_url": "https://relay.example", "request_timeout_seconds": 300})

    with pytest.raises(ValueError, match="hotkey_debounce_ms"):
        ClientConfig.from_mapping({"relay_url": "https://relay.example", "hotkey_debounce_ms": 25})


def test_client_config_rejects_incomplete_http_indicator() -> None:
    with pytest.raises(ValueError, match="indicator.http_url"):
        ClientConfig.from_mapping({"relay_url": "https://relay.example", "indicator": {"driver": "http"}})


def test_client_config_accepts_command_indicator() -> None:
    config = ClientConfig.from_mapping(
        {
            "relay_url": "https://relay.example",
            "indicator": {
                "driver": "command",
                "command": [r"C:\Program Files\QUB\LightBridge\lightbridge.exe", "--state", "{state}"],
            },
        }
    )

    assert config.indicator.driver == "command"
    assert config.indicator.command[-1] == "{state}"
