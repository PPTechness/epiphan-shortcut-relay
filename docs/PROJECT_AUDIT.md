# QUB Epiphan Shortcut Relay - Project Audit

## Audit Summary

The project is a credible pilot-ready design for restoring F9/F10 recording controls on Windows lectern PCs without placing Epiphan credentials, recorder IDs, or room IP addresses on endpoints.

The core architecture is sound:

- Windows client: listens for F9/F10, calls the relay, shows toast feedback, and optionally updates a Kuando light.
- Relay server: validates the PC identity, maps the PC to a room recorder, then calls the Epiphan REST or legacy API.
- Deployment tooling: Docker/Nginx for the relay, PowerShell/PyInstaller/Intune for the client.
- Documentation: handover guide, Intune guide, generated DOCX/PDF material, and architecture images.
- Tests: coverage for client config, relay client, server trigger security, Epiphan REST/legacy control, light mapping, and build settings.

## Current Project Pack Status

| Area | Current status | Reason |
| --- | --- | --- |
| Relay API | `/trigger` accepts `POST` only; `GET /trigger` is rejected. | F9/F10 changes recording state, so safe deployments should not expose it as a cacheable or link-clickable method. |
| Client API call | The Windows client sends trigger requests with `POST`. | Aligns the client with the safer trigger method. |
| Support tracing | The Windows client sends an `X-Correlation-ID` with each trigger request. | Helps support match a lecturer-visible failure to relay logs. |
| Correlation ID handling | The relay accepts only short, log-safe correlation IDs and generates a new ID for malformed input. | Prevents confusing or unsafe support log entries while preserving traceability. |
| Duplicate shortcut handling | The client blocks a second shortcut action while one is in flight, and the relay serialises actions per room inside a worker. | Avoids racing pause/resume/stop requests against the same recording session. |
| Client config validation | Indicator driver settings are validated, including required `http_url` or `command` bridge settings. | Prevents silent no-op light behaviour when bridge mode is selected incorrectly. |
| Client timing validation | Request timeouts and hotkey debounce values have sensible bounds. | Prevents managed configuration mistakes from creating a hung or over-sensitive classroom client. |
| Client TOML loading | Client configuration loading tolerates a UTF-8 byte-order mark. | Prevents Windows PowerShell/managed tooling from producing a TOML file that Python refuses to parse. |
| Installer validation | The Intune installer validates the EXE path, HTTPS relay URL, certificate pair settings, bridge settings, and writes BOM-free UTF-8 TOML. | Catches broken packages or unsafe relay addresses before a classroom PC is left in a bad state. |
| Epiphan REST selection | REST event queries use the documented `/schedule/events` status filter, understand Unix and ISO event start values, and start the earliest eligible scheduled event. | Avoids starting the wrong future event and handles common API timestamp shapes. |
| Epiphan command validation | Selected CMS event IDs and legacy recorder IDs are validated before a command is sent. | Keeps bad mapping/API data from forming unsafe or ambiguous device requests. |
| Proxy trust guard | `TRUSTED_PROXY_CIDRS` is required when mTLS is enabled, and the supplied Docker Compose pins Nginx to a trusted internal IP. | Fails closed instead of trusting spoofable mTLS headers from an unexpected peer. |
| Readiness checks | `/readyz` reports not-ready if the Epiphan password or required trusted proxy setting is missing. | Lets monitoring catch unsafe or incomplete relay configuration before live use. |
| Quick cheat sheet | `docs/QUICK_CHEATSHEET.md` provides the short non-technical view. | Supports project discussion and service-area conversations. |
| Handover source | The DOCX/PDF are generated from `tools/build_handover_doc.py` and `tools/build_handover_pdf.py`. | Keeps the polished handover documents reproducible and aligned with the project files. |

## Key Strengths

- Sensitive Epiphan details stay central rather than being copied to every classroom PC.
- mTLS design gives the relay a way to reject requests from the wrong device.
- Room mappings can be disabled centrally without uninstalling the client.
- `cms_first` control mode prioritises Panopto/CMS event state but leaves an explicit fallback path.
- The Kuando light design includes direct, command bridge, HTTP bridge, and disabled modes.
- The deployment approach fits QUB-style managed Windows estates through Intune.

## Remaining Decisions For QUB

| Decision | Why it matters | Suggested owner |
| --- | --- | --- |
| Final relay DNS name | This becomes the stable address deployed to all lectern PCs. | Network/DNS |
| Relay hosting platform | Determines backup, patching, monitoring, and operational ownership. | Infrastructure |
| Certificate model | The relay must know which lectern PCs are trusted. | PKI, endpoint, security |
| Epiphan API account | The relay needs a low-privilege Operator account, not a broad admin account. | Epiphan administrator |
| Epiphan IP and recorder ID source of truth | Room mappings must be accurate before deployment. | AV/Epiphan support |
| Kuando light ownership | Two services should not fight over the same USB light. | AV/Panopto and endpoint |
| Pilot room | The first room should be realistic but low risk. | AV/Panopto service owner |
| Rollback process | The team needs a quick way to disable a room or remove the client. | Endpoint and service desk |

## Risks To Manage Before Wider Rollout

- Direct access to FastAPI must stay blocked; clients should reach only Nginx with mTLS enabled.
- `TRUSTED_PROXY_CIDRS` must match the proxy source IP/subnet seen by FastAPI. The supplied Docker Compose stack uses `172.28.0.10/32`; change this if the deployment network changes.
- The Epiphan Operator password must be stored only on the relay host or approved secret store.
- The actual Epiphan REST status values and CMS event timing should be validated against QUB's firmware/Panopto workflow during the pilot.
- If the existing Panopto light service owns the Kuando USB device, use command/HTTP bridge mode or disable direct light control.
- SQLite is acceptable for a controlled pilot, but backup/restore ownership must be clear before production use.
- The project folder is not currently a Git repository, so version control and release tagging should be agreed before production rollout.

## Pilot Go/No-Go Gate

Proceed beyond pilot only when these are all true:

- The relay is reachable through the agreed DNS name with valid TLS.
- Nginx rejects requests without a trusted client certificate.
- FastAPI rejects forwarded mTLS headers from any source outside the configured trusted proxy CIDR/IP.
- `/readyz` returns `ok`; if it returns `not_ready`, do not pilot until the missing setting is fixed.
- The pilot PC certificate identity matches the relay room mapping.
- F9 pause/resume and F10 stop work on a real test event.
- Client notifications and Kuando light states are understandable to a lecturer.
- The service desk has a first-line checklist and escalation route.
- A room can be disabled quickly without editing code or uninstalling the app.
