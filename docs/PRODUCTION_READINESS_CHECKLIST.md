# QUB Epiphan Shortcut Relay - Production Readiness Checklist

Use this checklist before moving from a pilot room to wider teaching-room rollout. Each item should have a named owner and evidence, such as a screenshot, command output, change ticket, or test result.

## 1. Architecture And Ownership

| Check | Owner | Evidence |
| --- | --- | --- |
| Relay DNS name is final and documented. | Network/DNS |  |
| Relay host, patching owner, backup owner, and monitoring owner are named. | Infrastructure |  |
| FastAPI is reachable only through the mTLS reverse proxy, not directly from lectern PCs. | Infrastructure/security |  |
| Rollback path is agreed: disable room mapping, uninstall client, or stop relay. | Endpoint/service desk |  |

## 2. Relay Security

| Check | Owner | Evidence |
| --- | --- | --- |
| Server TLS certificate matches the relay DNS name. | PKI/infrastructure |  |
| Nginx requires a valid client certificate from the approved client CA. | PKI/infrastructure |  |
| `REQUIRE_MTLS=true` in relay configuration. | Infrastructure |  |
| `TRUSTED_PROXY_CIDRS` matches the exact Nginx or proxy source seen by FastAPI. | Infrastructure/security |  |
| `/readyz` returns `ok` only after secrets, database, and trusted proxy settings are configured. | Infrastructure |  |
| Direct spoofed mTLS headers from outside `TRUSTED_PROXY_CIDRS` are rejected. | Security |  |
| Epiphan Operator credentials are stored only on the relay host or approved secret store. | AV/infrastructure |  |

## 3. Room Mapping

| Check | Owner | Evidence |
| --- | --- | --- |
| Each pilot room has the correct lectern PC name. | Endpoint/classroom IT |  |
| Each room has the correct Epiphan IP/address and recorder ID. | AV/Epiphan |  |
| Each enabled room has an expected certificate subject or serial recorded. | PKI/endpoint |  |
| Unused or incomplete room mappings are disabled. | AV/service desk |  |
| `server/scripts/manage_rooms.py list` shows the expected enabled rooms only. | Infrastructure |  |

## 4. Windows Client

| Check | Owner | Evidence |
| --- | --- | --- |
| Client EXE is built from the reviewed source and packaged through Intune. | Endpoint |  |
| Installer uses an HTTPS relay URL. | Endpoint |  |
| `client.toml` contains no Epiphan IPs, recorder IDs, usernames, or passwords. | Endpoint/security |  |
| Client certificate/key deployment follows QUB policy and is protected by endpoint controls. | PKI/endpoint/security |  |
| Tray app starts in the interactive user session after sign-in. | Endpoint |  |
| F9/F10 do not launch overlapping actions when pressed repeatedly. | Endpoint/AV |  |

## 5. Epiphan And Panopto/CMS

| Check | Owner | Evidence |
| --- | --- | --- |
| Pearl REST API is reachable from the relay. | AV/Epiphan |  |
| `cms_first` is confirmed as the pilot default unless a room needs `cms` or `legacy`. | AV/Panopto |  |
| Event lookahead and start grace windows match the teaching workflow. | AV/Panopto |  |
| Legacy mode is documented as start/stop fallback, not true pause/resume. | AV/Panopto |  |

## 6. Pilot Acceptance Tests

| Test | Expected result | Evidence |
| --- | --- | --- |
| Request without a client certificate. | Nginx rejects the request. |  |
| Valid certificate but unmapped PC. | Relay returns `not_mapped`. |  |
| Valid certificate for the wrong mapped PC. | Relay returns `not_authorised`. |  |
| Spoofed mTLS headers from outside trusted proxy CIDR. | Relay returns `not_authorised` or `relay_misconfigured`. |  |
| `GET /trigger`. | Relay returns method not allowed. |  |
| F9 during running CMS/Panopto event. | Recording pauses; toast says paused; light turns yellow/orange. |  |
| F9 during paused CMS/Panopto event. | Recording resumes; toast says resumed; light turns red. |  |
| F10 during running or paused event. | Recording stops; toast says stopped; light turns grey/off. |  |
| Relay unavailable. | Client shows a clear failure message with a correlation ID. |  |
| Existing Panopto light service present. | Direct light control is disabled or bridged; no USB ownership conflict. |  |

## 7. Go/No-Go

Proceed beyond pilot only when all critical security checks, F9/F10 workflow tests, support escalation notes, and rollback actions have named owners and recorded evidence.
