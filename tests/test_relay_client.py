from __future__ import annotations

from client.epiphan_client.config import ClientConfig
from client.epiphan_client.relay_client import RelayClient


class FakeResponse:
    status_code = 200
    reason = "OK"

    def json(self):
        return {
            "ok": True,
            "effective_action": "paused",
            "message": "CMS event paused.",
            "correlation_id": "abc",
        }


def test_relay_client_encodes_hostname_action_and_correlation_id(monkeypatch) -> None:
    config = ClientConfig.from_mapping({"relay_url": "https://relay.example"})
    client = RelayClient(config)
    client.computer_name = "QUB-LEC-LANY101"
    captured = {}

    def fake_post(url, **kwargs):
        captured["url"] = url
        captured["kwargs"] = kwargs
        return FakeResponse()

    monkeypatch.setattr(client.session, "post", fake_post)
    result = client.trigger("f9")

    assert result.ok is True
    assert captured["url"] == "https://relay.example/trigger"
    assert captured["kwargs"]["params"] == {"computer_name": "QUB-LEC-LANY101", "action": "f9"}
    assert captured["kwargs"]["cert"] is None
    assert "X-Correlation-ID" in captured["kwargs"]["headers"]
    assert result.correlation_id == "abc"


def test_relay_client_rejects_unknown_action_without_request(monkeypatch) -> None:
    config = ClientConfig.from_mapping({"relay_url": "https://relay.example"})
    client = RelayClient(config)

    def fake_post(_url, **_kwargs):
        raise AssertionError("No request should be sent for an invalid action")

    monkeypatch.setattr(client.session, "post", fake_post)
    result = client.trigger("f11")

    assert result.ok is False
    assert result.error == "invalid_action"


def test_relay_client_preserves_correlation_id_for_invalid_json(monkeypatch) -> None:
    class InvalidJsonResponse:
        status_code = 502
        reason = "Bad Gateway"

        def json(self):
            raise ValueError("not json")

    config = ClientConfig.from_mapping({"relay_url": "https://relay.example"})
    client = RelayClient(config)

    monkeypatch.setattr(client.session, "post", lambda _url, **_kwargs: InvalidJsonResponse())
    result = client.trigger("f9")

    assert result.ok is False
    assert result.error == "relay_invalid"
    assert result.correlation_id
