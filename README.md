# QUB Epiphan F9/F10 Shortcut Relay

Secure two-part system for restoring familiar F9/F10 recording controls on Windows lectern PCs while keeping Epiphan credentials and hardware mappings off the endpoint.

```text
Epiphan/
|-- README.md
|-- requirements.txt
|-- pytest.ini
|-- client/                 Windows tray client, config template, and Intune install scripts
|-- server/                 FastAPI relay, Docker/Nginx deployment files, and room-mapping scripts
|-- docs/                   Handover guide, quick cheat sheet, audit, and deployment notes
|-- tests/                  Automated tests for the client, relay, Epiphan control, and light mapping
`-- tools/                  Rebuild scripts and requirements for the handover DOCX/PDF
```

## Architecture

The Windows client runs in the tray, detects global F9/F10 key presses, and sends only the local computer name and requested action to the relay. It stores no Epiphan IP addresses, recorder IDs, usernames, or passwords.

The relay resolves the computer name to an Epiphan device in SQLite, validates the machine certificate identity forwarded by the mTLS reverse proxy, then calls the Pearl REST API. The client sends trigger requests with `POST /trigger` and an `X-Correlation-ID` support trace value. CMS/Panopto event controls are used first because they support real pause/resume semantics. Legacy CGI recorder control is available as an explicit fallback mode.

The Windows client can also synchronise a local Kuando indicator light after each successful action: red for recording, yellow/orange for paused, grey for stopped/ready, and blue for errors.
If the existing Panopto light service has exclusive control of the USB device, set the client indicator driver to `command` or `http` and bridge through an approved local service, or disable the indicator layer for that PC.

## Project Handover Docs

- [Quick cheat sheet](docs/QUICK_CHEATSHEET.md): non-technical steps, terms, addresses, and QUB roles to involve.
- [Technical intake form](docs/TECH_TEAM_DATA_COLLECTION_FORM.md): simple form for collecting relay hosting, network, certificate, Epiphan, room, Intune, and pilot-test details.
- [Project audit](docs/PROJECT_AUDIT.md): what has been reviewed, what was improved, and remaining pilot decisions.
- [Production readiness checklist](docs/PRODUCTION_READINESS_CHECKLIST.md): sign-off checks for security, deployment, support, and pilot acceptance.
- [Intune deployment guide](docs/INTUNE_DEPLOYMENT.md): Windows packaging and rollout notes.
- [Setup and handover DOCX](docs/QUB_Epiphan_Shortcut_Relay_Setup_and_Handover.docx): polished handover document for project discussion and technical onboarding.
- [Setup and handover PDF](docs/QUB_Epiphan_Shortcut_Relay_Setup_and_Handover.pdf): read-only version of the handover guide.

## Quick Start: Relay

```powershell
cd server
Copy-Item .env.example .env
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/init_db.py
python scripts/manage_rooms.py add `
  --computer-name QUB-LEC-LANY101 `
  --epiphan-ip 10.10.20.30 `
  --recorder-id 1 `
  --control-mode cms_first `
  --expected-subject "CN=QUB-LEC-LANY101"
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

For production, run the Docker Compose stack and expose FastAPI only through the supplied Nginx mTLS reverse proxy.
The supplied Docker Compose file pins Nginx to `172.28.0.10` on an internal bridge network and sets `TRUSTED_PROXY_CIDRS=172.28.0.10/32` for the relay. If QUB deploys through a different proxy, set `TRUSTED_PROXY_CIDRS` to the exact proxy source IP/CIDR seen by FastAPI before enabling mTLS.

## Quick Start: Client

```powershell
cd client
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python build_exe.py
```

Deploy `dist\QUB-Epiphan-Shortcuts.exe` with the PowerShell installer in `client\install`. The client reads `C:\ProgramData\QUB\EpiphanShortcuts\client.toml`.
The installer writes TOML as UTF-8 without a byte-order mark, and the client loader tolerates a BOM if a managed Windows process adds one later.

## Testing

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt -r server\requirements.txt
python -m pytest -q
```

To rebuild the DOCX/PDF handover files, install the document tool dependencies as well:

```powershell
pip install -r tools\requirements.txt
python tools\build_handover_doc.py
python tools\build_handover_pdf.py
```

## Controls

- F9: pause a running CMS event, resume a paused CMS event, or start a scheduled event if it is inside the configured early-start window.
- F10: stop a running or paused CMS event.
- Trigger API: use `POST /trigger?computer_name=PC-NAME&action=f9` or `f10`. `GET /trigger` is intentionally rejected because the endpoint changes recording state.

## Security Notes

- Use HTTPS and mTLS at the reverse proxy.
- Restrict direct network access to the FastAPI container so clients cannot spoof mTLS headers.
- Configure `TRUSTED_PROXY_CIDRS`; the relay fails closed when mTLS is enabled without a trusted proxy source.
- Use an Epiphan Operator account with the minimum privileges required for event control.
- Store `.env`, SQLite data, and certificate material outside the image and protect them with host permissions.

## References

- [Pearl Device REST API](https://epiphan-video.github.io/pearl_api_swagger_ui/)
- [Pearl Legacy API Guide](https://www.epiphan.com/userguides/pdfs/Epiphan-Pearl-API-Guide.pdf)
