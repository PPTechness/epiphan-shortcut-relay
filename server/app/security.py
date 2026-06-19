from __future__ import annotations

import ipaddress
from dataclasses import dataclass

from fastapi import Request

from .config import Settings
from .models import RoomMapping


class SecurityError(Exception):
    def __init__(self, message: str, error: str = "not_authorised") -> None:
        super().__init__(message)
        self.error = error
        self.message = message


@dataclass(frozen=True)
class ClientIdentity:
    verified: bool
    subject_dn: str | None
    serial: str | None


def extract_client_identity(request: Request, settings: Settings) -> ClientIdentity:
    trusted_proxy_cidrs = settings.trusted_proxy_cidr_list
    if settings.require_mtls:
        if not trusted_proxy_cidrs:
            raise SecurityError(
                "TRUSTED_PROXY_CIDRS must be configured when REQUIRE_MTLS is true.",
                error="relay_misconfigured",
            )
        _validate_trusted_proxy_peer(request, trusted_proxy_cidrs)

    verify_value = request.headers.get(settings.mtls_verify_header, "")
    subject_dn = request.headers.get(settings.mtls_subject_header)
    serial = request.headers.get(settings.mtls_serial_header)
    verified = verify_value.upper() == settings.mtls_success_value.upper()

    if settings.require_mtls and not verified:
        raise SecurityError("Client certificate verification failed or was not supplied.")

    return ClientIdentity(verified=verified, subject_dn=subject_dn, serial=serial)


def validate_identity_for_room(identity: ClientIdentity, room: RoomMapping) -> None:
    """Ensure the mTLS identity is the PC that the request claims to be.

    The strongest configuration is an exact expected subject or serial per room.
    Where that is not populated yet, the subject must at least contain the
    mapped computer name, which fits common CN-based machine certificates.
    """

    if not identity.verified:
        return

    if room.expected_client_serial:
        if not identity.serial or identity.serial.upper() != room.expected_client_serial.upper():
            raise SecurityError("Client certificate serial does not match this room mapping.")
        return

    if room.expected_client_subject:
        if not identity.subject_dn or identity.subject_dn.upper() != room.expected_client_subject.upper():
            raise SecurityError("Client certificate subject does not match this room mapping.")
        return

    if not identity.subject_dn or room.computer_name.upper() not in identity.subject_dn.upper():
        raise SecurityError("Client certificate subject does not contain the mapped computer name.")


def _validate_trusted_proxy_peer(request: Request, trusted_proxy_cidrs: list[str]) -> None:
    client_host = request.client.host if request.client else None
    if not client_host:
        raise SecurityError("Request peer could not be identified.")

    try:
        client_ip = ipaddress.ip_address(client_host)
    except ValueError as exc:
        raise SecurityError("Request did not arrive from an IP-addressed reverse proxy.") from exc

    for cidr in trusted_proxy_cidrs:
        if client_ip in ipaddress.ip_network(cidr, strict=False):
            return

    raise SecurityError("Request did not arrive through a trusted mTLS reverse proxy.")
