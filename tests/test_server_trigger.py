from __future__ import annotations

from fastapi.testclient import TestClient

from server.app.config import Settings
from server.app.db import initialise_database, make_engine, make_session_factory
from server.app.main import create_app
from server.app.models import ControlMode, RoomMapping
from server.app.services.relay import RelayResult


class FakeRelayService:
    async def trigger(self, _room, _action):
        return RelayResult(True, "CMS event paused.", "paused")


def build_client(
    tmp_path,
    *,
    require_mtls: bool = True,
    trusted_proxy_cidrs: list[str] | None = None,
    client_host: str = "127.0.0.1",
) -> TestClient:
    settings = Settings(
        database_url=f"sqlite:///{tmp_path / 'relay.db'}",
        epiphan_username="operator",
        epiphan_password="secret",
        require_mtls=require_mtls,
        trusted_proxy_cidrs=trusted_proxy_cidrs if trusted_proxy_cidrs is not None else ["127.0.0.1/32"],
    )
    app = create_app(settings)
    app.state.relay_service = FakeRelayService()

    engine = make_engine(settings)
    initialise_database(engine)
    session_factory = make_session_factory(engine)
    with session_factory() as session:
        session.add(
            RoomMapping(
                computer_name="QUB-LEC-LANY101",
                epiphan_ip="10.0.0.10",
                epiphan_recorder_id="1",
                control_mode=ControlMode.CMS,
                expected_client_subject="CN=QUB-LEC-LANY101",
            )
        )
        session.commit()

    return TestClient(app, client=(client_host, 50000))


def test_missing_mtls_header_returns_403(tmp_path) -> None:
    client = build_client(tmp_path)
    response = client.post("/trigger", params={"computer_name": "QUB-LEC-LANY101", "action": "f9"})

    assert response.status_code == 403
    assert response.json()["error"] == "not_authorised"


def test_missing_trusted_proxy_config_returns_503(tmp_path) -> None:
    client = build_client(tmp_path, trusted_proxy_cidrs=[])
    response = client.post(
        "/trigger",
        params={"computer_name": "QUB-LEC-LANY101", "action": "f9"},
        headers={"X-SSL-Client-Verify": "SUCCESS", "X-SSL-Client-Subject-DN": "CN=QUB-LEC-LANY101"},
    )

    assert response.status_code == 503
    assert response.json()["error"] == "relay_misconfigured"


def test_readyz_reports_missing_trusted_proxy_config(tmp_path) -> None:
    client = build_client(tmp_path, trusted_proxy_cidrs=[])
    response = client.get("/readyz")

    assert response.status_code == 503
    assert response.json()["message"] == "TRUSTED_PROXY_CIDRS is required when REQUIRE_MTLS is true."


def test_trigger_rejects_get_requests(tmp_path) -> None:
    client = build_client(tmp_path)
    response = client.get(
        "/trigger",
        params={"computer_name": "QUB-LEC-LANY101", "action": "f9"},
        headers={"X-SSL-Client-Verify": "SUCCESS", "X-SSL-Client-Subject-DN": "CN=QUB-LEC-LANY101"},
    )

    assert response.status_code == 405


def test_unknown_room_returns_404(tmp_path) -> None:
    client = build_client(tmp_path)
    response = client.post(
        "/trigger",
        params={"computer_name": "UNKNOWN-PC", "action": "f9"},
        headers={"X-SSL-Client-Verify": "SUCCESS", "X-SSL-Client-Subject-DN": "CN=UNKNOWN-PC"},
    )

    assert response.status_code == 404
    assert response.json()["error"] == "not_mapped"


def test_certificate_subject_mismatch_returns_403(tmp_path) -> None:
    client = build_client(tmp_path)
    response = client.post(
        "/trigger",
        params={"computer_name": "QUB-LEC-LANY101", "action": "f9"},
        headers={"X-SSL-Client-Verify": "SUCCESS", "X-SSL-Client-Subject-DN": "CN=OTHER-PC"},
    )

    assert response.status_code == 403
    assert response.json()["error"] == "not_authorised"


def test_untrusted_proxy_peer_returns_403(tmp_path) -> None:
    client = build_client(tmp_path, trusted_proxy_cidrs=["127.0.0.1/32"], client_host="10.10.10.10")
    response = client.post(
        "/trigger",
        params={"computer_name": "QUB-LEC-LANY101", "action": "f9"},
        headers={"X-SSL-Client-Verify": "SUCCESS", "X-SSL-Client-Subject-DN": "CN=QUB-LEC-LANY101"},
    )

    assert response.status_code == 403
    assert response.json()["error"] == "not_authorised"


def test_trusted_proxy_peer_accepts_forwarded_mtls_identity(tmp_path) -> None:
    client = build_client(tmp_path, trusted_proxy_cidrs=["127.0.0.1/32"], client_host="127.0.0.1")
    response = client.post(
        "/trigger",
        params={"computer_name": "QUB-LEC-LANY101", "action": "f9"},
        headers={"X-SSL-Client-Verify": "SUCCESS", "X-SSL-Client-Subject-DN": "CN=QUB-LEC-LANY101"},
    )

    assert response.status_code == 200
    assert response.json()["ok"] is True


def test_successful_trigger_returns_effective_action(tmp_path) -> None:
    client = build_client(tmp_path)
    response = client.post(
        "/trigger",
        params={"computer_name": "QUB-LEC-LANY101", "action": "f9"},
        headers={"X-SSL-Client-Verify": "SUCCESS", "X-SSL-Client-Subject-DN": "CN=QUB-LEC-LANY101"},
    )

    assert response.status_code == 200
    assert response.json()["ok"] is True
    assert response.json()["effective_action"] == "paused"
