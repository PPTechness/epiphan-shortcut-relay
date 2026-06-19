from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "QUB_Epiphan_Shortcut_Relay_Setup_and_Handover.docx"
NETWORK_IMAGE = ROOT / "docs" / "assets" / "epiphan-network-architecture.png"
LECTURER_IMAGE = ROOT / "docs" / "assets" / "lecturer-experience.png"

QUB_BLUE = "002452"
QUB_RED = "B90E31"
QUB_GOLD = "FABD0F"
LIGHT_BLUE = "EAF1F8"
LIGHT_GOLD = "FFF5D6"
LIGHT_RED = "F8E6EA"
MID_GREY = "5D6673"
PALE_GREY = "F4F6F8"
WHITE = "FFFFFF"


def main() -> None:
    doc = Document()
    configure_document(doc)

    cover(doc)
    contents_note(doc)
    quick_cheatsheet(doc)
    source_folder_map(doc)
    recommended_design_decisions(doc)
    non_technical_brief(doc)
    overview_table(doc)
    qub_people_needed(doc)
    plain_english_glossary(doc)
    details_to_collect(doc)
    setup_order(doc)
    test_plan(doc)
    day_two_operations(doc)
    visuals(doc)
    appendices(doc)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(OUT)


def configure_document(doc: Document) -> None:
    section = doc.sections[0]
    section.top_margin = Cm(1.7)
    section.bottom_margin = Cm(1.5)
    section.left_margin = Cm(1.8)
    section.right_margin = Cm(1.8)

    styles = doc.styles
    styles["Normal"].font.name = "Aptos"
    styles["Normal"].font.size = Pt(10.5)
    styles["Normal"].paragraph_format.space_after = Pt(6)
    styles["Normal"].paragraph_format.line_spacing = 1.08

    for name, size, colour in [
        ("Title", 28, QUB_BLUE),
        ("Heading 1", 17, QUB_BLUE),
        ("Heading 2", 13, QUB_RED),
        ("Heading 3", 11.5, QUB_BLUE),
    ]:
        style = styles[name]
        style.font.name = "Aptos Display"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = rgb(colour)
        style.paragraph_format.space_before = Pt(10)
        style.paragraph_format.space_after = Pt(5)

    styles["List Bullet"].font.name = "Aptos"
    styles["List Number"].font.name = "Aptos"


def cover(doc: Document) -> None:
    add_colour_band(doc, QUB_BLUE, height_twips=440)
    title = doc.add_paragraph()
    title.style = "Title"
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    title.add_run("QUB Epiphan F9/F10 Shortcut Relay\n").bold = True
    subtitle = title.add_run("Setup and Handover Guide")
    subtitle.font.size = Pt(18)
    subtitle.font.color.rgb = rgb(QUB_RED)

    p = doc.add_paragraph()
    p.add_run("Purpose: ").bold = True
    p.add_run(
        "restore familiar F9/F10 recording controls for lecturers using Epiphan Pearl recorders, "
        "without storing Epiphan passwords or room hardware details on classroom PCs."
    )

    add_callout(
        doc,
        "Plain English summary",
        "A small app sits quietly in the Windows system tray on each lectern PC. When a lecturer presses F9 or F10, "
        "the PC asks a secure central relay what to do. The relay knows which Epiphan recorder belongs to that room, "
        "checks the request is from the correct PC, then sends the pause/resume or stop command to the recorder. "
        "The lecturer sees a clear on-screen toast and the Kuando light changes colour.",
        LIGHT_BLUE,
    )

    meta = [
        ("Working name", "Epiphan Relay"),
        ("Audience", "AV support, classroom IT, endpoint management, infrastructure, and service owners"),
        ("Document type", "Deployment plan, setup checklist, and operational handover"),
        ("Client platform", "Windows lectern PCs, Python 3.11 app packaged as an Intune Win32 app"),
        ("Relay platform", "FastAPI service on a central Linux VM or container host"),
        ("Light colours", "Red = recording, yellow/orange = paused, grey = stopped/ready, blue = error"),
    ]
    add_table(doc, ["Item", "Detail"], meta, widths=[1.7, 4.9])
    doc.add_page_break()


def contents_note(doc: Document) -> None:
    add_heading(doc, "How To Use This Guide", 1)
    add_body(
        doc,
        "This guide sets out the proposed Epiphan Relay approach, the project folder contents, the information still needed, "
        "and the checks required before any pilot or wider rollout."
    )
    add_body(
        doc,
        "The intended ownership model is collaborative: AV/Panopto validates the room workflow and Epiphan details, "
        "Endpoint/Intune handles the Windows client deployment, Infrastructure/PKI handles the relay and certificates, "
        "and Service Desk/classroom support confirms the operational support path."
    )


def quick_cheatsheet(doc: Document) -> None:
    add_heading(doc, "Quick Cheat Sheet", 1)
    add_callout(
        doc,
        "The one-sentence plan",
        "Put a small app on each lectern PC so F9/F10 feels normal for lecturers, but keep the sensitive Epiphan "
        "room addresses and passwords on a secure central relay instead of on the classroom computer.",
        LIGHT_BLUE,
    )
    rows = [
        ("1", "Choose one pilot room that is low risk but realistic."),
        ("2", "Collect the room PC name, Epiphan IP address, recorder ID, and certificate identity."),
        ("3", "Create the central relay address, TLS certificate, and mTLS client-certificate trust."),
        ("4", "Add the pilot room mapping to the relay database."),
        ("5", "Build and package the Windows client with Intune."),
        ("6", "Deploy to the pilot lectern PC and confirm the tray app starts at sign-in."),
        ("7", "Run a Panopto/CMS test recording, then test F9 pause/resume and F10 stop."),
        ("8", "Review support evidence and roll out in controlled batches only after pilot sign-off."),
    ]
    add_table(doc, ["Step", "What needs doing"], rows, widths=[0.7, 5.9], font_size=9.2)

    add_heading(doc, "What The Lecturer Experiences", 2)
    for item in [
        "F9 pauses a running recording, resumes a paused recording, or starts a scheduled recording inside the agreed early-start window.",
        "F10 stops a running or paused recording.",
        "A short desktop notification confirms what happened.",
        "The Kuando light gives a simple status signal: red recording, yellow/orange paused, grey stopped/ready, blue error.",
    ]:
        add_bullet(doc, item)


def source_folder_map(doc: Document) -> None:
    add_heading(doc, "Project Folder Map", 1)
    add_body(
        doc,
        "The parent Epiphan folder is intended to work as a portable project pack. Start with README.md, then use the table "
        "below to route each part to the appropriate service area."
    )
    rows = [
        ("README.md", "First file to read. Explains the architecture, quick-start commands, controls, security notes, and project docs."),
        ("docs/QUB_Epiphan_Shortcut_Relay_Setup_and_Handover.docx", "This handover guide. Use it for project explanation, sign-off, and technical onboarding."),
        ("docs/QUICK_CHEATSHEET.md", "Plain-English steps, terms, addresses, and QUB roles for project conversations."),
        ("docs/PROJECT_AUDIT.md", "Audit summary, decisions already made, risks, and remaining QUB confirmation points."),
        ("docs/PRODUCTION_READINESS_CHECKLIST.md", "Owner-and-evidence checklist for pilot sign-off and wider rollout readiness."),
        ("docs/INTUNE_DEPLOYMENT.md", "Windows Intune packaging and deployment instructions for the lectern PC client."),
        ("docs/assets/", "Source images used by this handover document."),
        ("client/", "Windows tray app source code. This listens for F9/F10 and calls the relay."),
        ("client/run_client.py", "Package-safe entrypoint used by PyInstaller to launch the tray client."),
        ("client/config/client.example.toml", "Template for the client settings placed under C:\\ProgramData\\QUB\\EpiphanShortcuts\\client.toml."),
        ("client/install/", "PowerShell installer, startup registration, and uninstall scripts for Intune packaging."),
        ("server/", "Central relay server source. This is the part hosted on the internal server or container host."),
        ("server/app/main.py", "FastAPI endpoints: health checks and POST /trigger."),
        ("server/deployment/nginx-mtls.conf", "Nginx TLS/mTLS reverse-proxy config. This is where the server certificate and client CA are referenced."),
        ("server/.env.example", "Template for relay runtime settings and Epiphan Operator credentials. Copy to server/.env on the host; do not commit secrets."),
        ("server/scripts/manage_rooms.py", "Command used to add, list, disable, or import room mappings."),
        ("tests/", "Automated tests for relay security, Epiphan control selection, client config, and light-state mapping."),
        ("tools/", "Scripts that regenerate this handover DOCX/PDF from source."),
        ("tools/requirements.txt", "Python dependencies needed only when rebuilding the generated handover documents."),
        ("requirements.txt", "Top-level test requirements; client and server also have their own requirements files."),
        ("pytest.ini", "Pytest configuration for the automated test suite."),
    ]
    add_table(doc, ["Path", "What it is for"], rows, widths=[2.35, 4.25], font_size=8.2)


def recommended_design_decisions(doc: Document) -> None:
    add_heading(doc, "Recommended Best-Practice Decisions", 1)
    add_body(
        doc,
        "These are the recommended defaults to take into technical discussions. They are deliberately conservative: one clear campus relay, "
        "central secrets, strong device identity, and a pilot-first rollout."
    )
    rows = [
        (
            "Project name",
            "Use Epiphan Relay as the working name when discussing the project.",
            "Short, understandable, and accurate: it describes the central service that relays F9/F10 requests to Epiphan devices.",
        ),
        (
            "Relay address",
            "Use one campus-wide DNS name such as https://epiphan-relay.qub.ac.uk.",
            "Each room does not need its own address. The relay uses the lectern PC name and room mapping database to find the correct Epiphan.",
        ),
        (
            "Server location",
            "Ask Infrastructure for an internal Linux VM, managed container host, or Azure-hosted internal service that can reach the AV network.",
            "This is internal infrastructure rather than a public web app. It should not be treated like a normal Vercel-style public site.",
        ),
        (
            "Certificates",
            "Use QUB's existing PKI/certificate process if available: server TLS for the relay DNS name and client certificates for managed lectern PCs.",
            "Certificates usually come from the university's certificate/endpoint process, not from the project code.",
        ),
        (
            "Control mode",
            "Use cms_first for the pilot unless AV/Panopto confirms a specific room should be cms only or legacy only.",
            "CMS/Panopto control gives the best pause/resume behaviour, while the legacy fallback helps with rooms that behave differently.",
        ),
        (
            "Kuando light",
            "Use direct busylight_core only if this app owns the USB light. Use HTTP or command bridge mode if an existing Panopto light service must remain in control.",
            "This avoids two applications competing for the same physical light and is the more future-proof operating model.",
        ),
        (
            "Trigger API",
            "Use POST /trigger from the client; reject GET /trigger.",
            "Pressing F9/F10 changes recording state, so the API should not be cacheable or link-clickable.",
        ),
        (
            "Support trace",
            "Keep X-Correlation-ID in every client request.",
            "This lets support match a lecturer-visible failure to relay logs quickly.",
        ),
        (
            "Delay target",
            "Aim for a normal response of around 1-3 seconds, with a configured timeout of 5 seconds.",
            "The pilot should explicitly test that F9/F10 feels acceptable at the lectern.",
        ),
        (
            "Rollout",
            "Run one low-risk pilot room first, then expand in controlled batches.",
            "Protects live teaching and gives support teams time to validate room mappings and certificates.",
        ),
    ]
    add_table(doc, ["Decision", "Recommendation", "Reason"], rows, widths=[1.35, 2.55, 2.7], font_size=8.2)

    add_heading(doc, "Suggested Ask To Technical Teams", 2)
    add_callout(
        doc,
        "Suggested wording",
        "The proposed Epiphan Relay pilot needs a small internal Docker-based relay service that lectern PCs can call securely, "
        "and that can reach Epiphan devices on the AV network. The key points to confirm are the standard QUB hosting platform, "
        "DNS name, certificate route, firewall route, and pilot-room data source.",
        LIGHT_GOLD,
    )


def non_technical_brief(doc: Document) -> None:
    add_heading(doc, "What Has Been Created", 1)
    rows = [
        (
            "Windows tray client",
            "Runs silently on the lectern PC. It listens for F9 and F10, shows a QUB-branded notification, and updates the Kuando light.",
        ),
        (
            "Secure relay server",
            "Central service that receives the request, checks the PC identity, looks up the correct room recorder, and talks to the Epiphan unit.",
        ),
        (
            "Room mapping database",
            "SQLite table listing each Windows computer name, its Epiphan IP address, recorder ID, control mode, and expected certificate identity.",
        ),
        (
            "Deployment tooling",
            "Docker and Nginx for the relay, PowerShell and PyInstaller scripts for the Windows client, and Intune packaging guidance.",
        ),
        (
            "Test coverage",
            "Automated tests for relay security, Epiphan command selection, client configuration, and Kuando light colour mapping.",
        ),
    ]
    add_table(doc, ["Part", "What it does"], rows, widths=[1.6, 5.0])
    add_callout(
        doc,
        "Why this is safer",
        "The classroom PC never stores Epiphan usernames, passwords, recorder IDs, or hardware IP addresses. "
        "Those details stay on the secured relay, where they can be audited and changed centrally.",
        LIGHT_GOLD,
    )


def overview_table(doc: Document) -> None:
    add_heading(doc, "Roles And Responsibilities", 1)
    rows = [
        ("AV/Panopto owner", "Confirms how each room records, validates F9/F10 behaviour, signs off pilot rooms."),
        ("Endpoint/Intune admin", "Builds the client package, deploys certificates/configuration, assigns the app to lectern PCs."),
        ("Infrastructure admin", "Hosts the relay, DNS, TLS certificate, Nginx mTLS proxy, firewall rules, and monitoring."),
        ("Epiphan administrator", "Creates the Operator account, confirms recorder IDs, and checks firmware/API availability."),
        ("Service desk", "Uses the test checklist and troubleshooting table for first-line support."),
    ]
    add_table(doc, ["Owner", "Responsibility"], rows, widths=[1.7, 4.9])


def qub_people_needed(doc: Document) -> None:
    add_heading(doc, "QUB Service Areas To Involve", 1)
    add_body(
        doc,
        "This section identifies the service areas likely to be needed for a pilot. The actual QUB contacts can be confirmed "
        "through the normal service, governance, or change-management routes."
    )
    rows = [
        ("AV/Panopto service owner", "Confirm workflow, pilot room, test session, lecturer experience, and final sign-off."),
        ("Epiphan administrator or AV engineer", "Provide Epiphan IP addresses, recorder IDs, firmware/API confirmation, and the Operator account."),
        ("Endpoint/Intune administrator", "Package and deploy the Windows client, confirm startup behaviour, and manage endpoint configuration."),
        ("Network/DNS administrator", "Create the relay DNS name and firewall paths between lectern PCs, the relay, and Epiphan devices."),
        ("PKI/certificate administrator", "Provide the server certificate and trusted client-certificate chain for lectern PCs."),
        ("Infrastructure/Linux administrator", "Host Docker, Nginx, FastAPI, backups, service restart, patching, and monitoring."),
        ("Information security", "Review mTLS, credential storage, firewall exposure, logs, and administrative access."),
        ("Service desk/classroom support", "Own first-line checks, escalation, and room-disable process."),
        ("Change/release manager", "Protect teaching delivery by scheduling the pilot and phased rollout."),
    ]
    add_table(doc, ["Role or team", "What is needed from them"], rows, widths=[1.9, 4.7], font_size=8.8)


def plain_english_glossary(doc: Document) -> None:
    add_heading(doc, "Plain-English Terms And Addresses", 1)
    rows = [
        ("Relay", "The safe middleman that receives F9/F10 requests and talks to the correct Epiphan."),
        ("Relay URL", "The web address of the relay, for example https://epiphan-relay.qub.ac.uk."),
        ("DNS name", "A readable server name so PCs do not need a hard-coded raw IP address."),
        ("TLS certificate", "The padlock proof that the relay address is genuine."),
        ("mTLS", "Mutual TLS: the relay proves itself to the PC, and the PC proves itself to the relay."),
        ("Client certificate", "The proof installed on the lectern PC so the relay can trust it."),
        ("Certificate subject", "A name inside the certificate, often containing the Windows computer name."),
        ("Certificate serial", "A unique certificate number; usually stronger than relying only on a name."),
        ("Epiphan IP address", "The network address of the physical Epiphan Pearl device in a room."),
        ("Recorder ID", "The specific recording channel inside the Epiphan device."),
        ("CMS event", "The scheduled Panopto-style recording event controlled through the Epiphan API."),
        ("Legacy control", "Older Epiphan recorder commands; useful as fallback, but CMS event control is preferred."),
        ("Intune", "Microsoft's endpoint deployment tool used to install the client app on lectern PCs."),
        ("Kuando light", "The room status light: red recording, yellow/orange paused, grey ready/stopped, blue error."),
    ]
    add_table(doc, ["Term", "Meaning"], rows, widths=[1.75, 4.85], font_size=8.7)


def details_to_collect(doc: Document) -> None:
    add_heading(doc, "Details To Collect Before Setup", 1)
    add_body(doc, "Populate this table before the build. Missing details here are the usual cause of deployment delays.")
    rows = [
        ("Relay DNS name", "Example: epiphan-relay.qub.ac.uk", "Nginx TLS certificate and client config relay_url"),
        ("Relay host or VM", "Linux VM/container host name, IP, admin owner", "Docker Compose deployment"),
        ("Server TLS certificate", "Certificate and private key for the relay DNS name", "server/deployment/certs/server.crt and server.key"),
        ("Client CA certificate", "CA that issues trusted lectern PC certificates", "server/deployment/certs/qub-client-ca.crt"),
        ("Trusted proxy CIDR/IP", "Proxy source address FastAPI should trust for forwarded mTLS headers", "server/.env TRUSTED_PROXY_CIDRS"),
        ("Epiphan Operator username", "Operator-level API account", "server/.env EPIPHAN_USERNAME"),
        ("Epiphan Operator password", "Password stored only in relay .env or secret store", "server/.env EPIPHAN_PASSWORD"),
        ("Room computer names", "Windows names such as QUB-LEC-LANY101", "SQLite room mapping computer_name"),
        ("Epiphan IP per room", "Pearl Nano/Mini/Pearl-2 address on AV network", "SQLite room mapping epiphan_ip"),
        ("Recorder ID per room", "Recorder/channel ID, usually confirmed in Pearl admin/API", "SQLite room mapping epiphan_recorder_id"),
        ("Certificate subject or serial", "Expected machine certificate identity for each PC", "SQLite expected_client_subject or expected_client_serial"),
        ("Control mode", "cms, cms_first, or legacy", "SQLite control_mode; cms_first is the recommended default"),
        ("Kuando light approach", "Direct busylight_core, command bridge, HTTP bridge, or disabled", "client.toml [indicator] section"),
        ("Pilot room", "One low-risk teaching room for first end-to-end validation", "Deployment and acceptance test"),
    ]
    add_table(doc, ["Detail", "What to record", "Where it is added"], rows, widths=[1.45, 2.6, 2.55], font_size=8.5)

    add_callout(
        doc,
        "Important Kuando note",
        "If Panopto's existing light service already has exclusive control of the USB Kuando light, do not allow two "
        "independent apps to control the same light at the same time. Either use this client as the light controller, "
        "or set the indicator driver to a command/HTTP bridge that talks to an approved local light service.",
        LIGHT_RED,
    )


def setup_order(doc: Document) -> None:
    add_heading(doc, "Setup Order", 1)
    add_body(doc, "Complete each step, then run the verification listed for that step before moving on.")

    steps = [
        (
            "1. Confirm the pilot room and service owners",
            "Choose one room, one Epiphan recorder, one lectern PC, and one named support owner for testing.",
            "Record the PC name, Epiphan IP, recorder ID, Panopto test session, and expected Kuando light behaviour.",
            "The pilot room details are present in the collection table and agreed by AV, endpoint, and infrastructure owners.",
        ),
        (
            "2. Prepare the relay host",
            "Create or allocate a Linux VM/container host that can reach the Epiphan devices on the AV network.",
            "Copy the project server folder to the host, or build from source control once the repository is published.",
            "The host can reach one test Epiphan device over HTTP/HTTPS and can expose only Nginx on TCP 443 to lectern PCs.",
        ),
        (
            "3. Configure DNS, TLS, and mTLS",
            "Create the relay DNS name and issue a server TLS certificate. Export the client CA used for lectern PC certificates.",
            "Place certificates in server/deployment/certs as server.crt, server.key, and qub-client-ca.crt.",
            "A browser or curl call to the relay DNS shows TLS is valid, and Nginx rejects requests without a client certificate.",
        ),
        (
            "4. Configure relay secrets",
            "Copy server/.env.example to server/.env and populate Epiphan username/password plus environment settings.",
            "Add EPIPHAN_USERNAME, EPIPHAN_PASSWORD, DATABASE_URL, EPIPHAN_USE_HTTPS, EPIPHAN_VERIFY_TLS, EVENT_START_GRACE_SECONDS, REQUIRE_MTLS, and TRUSTED_PROXY_CIDRS once the proxy source is known.",
            "server/.env exists on the relay host, is not committed to source control, and is readable only by the service account.",
        ),
        (
            "5. Initialise the relay database",
            "Run the database initialisation script and add the pilot room mapping.",
            "Use scripts/init_db.py and scripts/manage_rooms.py add with the pilot PC name, Epiphan IP, recorder ID, control mode, and certificate identity.",
            "manage_rooms.py list shows the pilot room as enabled with the expected control mode and certificate identity.",
        ),
        (
            "6. Start the relay stack",
            "Start FastAPI and Nginx using Docker Compose, with SQLite data persisted in the Docker volume.",
            "Run docker compose up -d from the server folder.",
            "/healthz returns ok and /readyz returns ok through the mTLS-protected endpoint.",
        ),
        (
            "7. Build the Windows client executable",
            "On a clean Windows packaging machine, install client requirements and run the PyInstaller build script.",
            "Run python build_exe.py from the client folder. The output is dist/QUB-Epiphan-Shortcuts.exe.",
            "The EXE exists and starts on a test PC with a valid client.toml.",
        ),
        (
            "8. Prepare the Intune package",
            "Copy the EXE and install scripts into an Intune source folder, then package with the Microsoft Win32 Content Prep Tool.",
            "Use install.ps1 with RelayUrl, certificate paths, and indicator settings. Keep the relay URL as DNS, not an IP address.",
            "The .intunewin package uploads successfully and has a file detection rule for the installed EXE.",
        ),
        (
            "9. Deploy to the pilot PC",
            "Assign the app to the pilot lectern PC and confirm the machine certificate is present before the client starts.",
            "After sign-in, confirm the tray icon is visible and client.toml exists in C:\\ProgramData\\QUB\\EpiphanShortcuts.",
            "The tray app is running for the interactive user, not as a Windows service.",
        ),
        (
            "10. Run end-to-end classroom tests",
            "Start a Panopto/CMS test recording path, press F9 and F10, and observe the toast, Kuando light, relay logs, and recorder state.",
            "Use the testing checklist in the next section.",
            "All acceptance checks pass before expanding beyond the pilot room.",
        ),
        (
            "11. Roll out in controlled batches",
            "Add more room mappings, deploy to a small building or teaching cluster, then expand after support feedback.",
            "Use CSV import for room mappings once the pilot process is stable.",
            "No unsupported rooms receive the client until their mapping and certificate identity are present in the relay database.",
        ),
    ]

    for title, action, add_where, proof in steps:
        add_heading(doc, title, 2)
        add_labelled_paragraph(doc, "Action", action)
        add_labelled_paragraph(doc, "Add or configure", add_where)
        add_labelled_paragraph(doc, "Proof before moving on", proof)

    add_heading(doc, "Command Examples", 2)
    add_code(
        doc,
        """# Initialise database
cd server
python scripts/init_db.py

# Add one pilot room mapping
python scripts/manage_rooms.py add ^
  --computer-name QUB-LEC-LANY101 ^
  --epiphan-ip 10.10.20.30 ^
  --recorder-id 1 ^
  --control-mode cms_first ^
  --expected-subject "CN=QUB-LEC-LANY101"

# Check mappings
python scripts/manage_rooms.py list

# Start relay stack
docker compose up -d""",
    )

    add_heading(doc, "Client Configuration Example", 2)
    add_code(
        doc,
        """relay_url = "https://epiphan-relay.qub.ac.uk"
request_timeout_seconds = 5
verify_tls = true
client_cert_path = "C:\\ProgramData\\QUB\\EpiphanShortcuts\\certs\\client.pem"
client_key_path = "C:\\ProgramData\\QUB\\EpiphanShortcuts\\certs\\client.key"
hotkey_debounce_ms = 750

[indicator]
enabled = true
driver = "busylight_core"
blink_on_change = true""",
    )


def test_plan(doc: Document) -> None:
    doc.add_page_break()
    add_heading(doc, "Testing And Acceptance", 1)
    add_body(doc, "Run the checks in this order. Record the result and any evidence, such as screenshots or relay log excerpts.")
    rows = [
        ("Relay health", "Open /healthz through the relay DNS.", "Returns {status: ok}."),
        ("Relay readiness", "Open /readyz through the relay DNS with a valid client certificate.", "Returns ok after .env and database are configured."),
        ("mTLS rejection", "Try POST /trigger without a valid client certificate.", "Request is rejected before it reaches normal classroom control."),
        ("Proxy source rejection", "Call FastAPI directly or from a source outside TRUSTED_PROXY_CIDRS while spoofing mTLS headers.", "Relay returns not_authorised."),
        ("Method rejection", "Call GET /trigger.", "Relay returns method not allowed."),
        ("Unknown PC rejection", "Call POST /trigger with a computer name not in the database.", "Relay returns not_mapped."),
        ("Certificate mismatch", "Use a certificate identity that does not match the mapped PC.", "Relay returns not_authorised."),
        ("F9 pause", "Start a test CMS/Panopto event and press F9.", "Recording pauses, toast says Recording Paused, Kuando light turns yellow/orange."),
        ("F9 resume", "Press F9 again while paused.", "Recording resumes, toast says Recording Resumed or Started, Kuando light turns red."),
        ("F10 stop", "Press F10 during a running or paused event.", "Recording stops, toast says Recording Stopped, Kuando light goes grey/off."),
        ("Error visibility", "Disconnect relay or disable mapping during a controlled test.", "Toast shows action failed and Kuando light turns blue."),
        ("No secrets on PC", "Inspect client.toml and installation folder.", "No Epiphan IP, recorder ID, username, or password is present on the PC."),
    ]
    add_table(doc, ["Test", "How to run it", "Pass result"], rows, widths=[1.45, 2.65, 2.5], font_size=8.6)

    add_heading(doc, "Pilot Sign-Off Criteria", 2)
    for item in [
        "Lecturer can press F9/F10 without opening any Epiphan or Panopto admin interface.",
        "Toast notification is visible and understandable from normal lectern use.",
        "Kuando light matches the agreed colour states: red, yellow/orange, grey, and blue.",
        "Relay logs show the correct computer name and action without exposing the Epiphan password.",
        "Service desk has the troubleshooting table and knows how to disable a room mapping.",
    ]:
        add_bullet(doc, item)


def day_two_operations(doc: Document) -> None:
    add_heading(doc, "Support And Ongoing Operation", 1)
    rows = [
        ("Add a new room", "Run manage_rooms.py add or import-csv, then deploy the client to the PC through Intune."),
        ("Disable a room quickly", "Run manage_rooms.py disable --computer-name NAME. The client can remain installed but requests will be blocked."),
        ("Change Epiphan password", "Update server/.env or the secret store, then restart the relay container."),
        ("Replace certificates", "Update Nginx certificate files and restart Nginx. Do not change client mappings unless the certificate subject/serial changes."),
        ("Investigate failed F9/F10", "Check client toast message, Kuando colour, relay response error, room mapping, mTLS identity, and Epiphan/Panopto event state."),
        ("Existing Panopto light service conflict", "Choose one controller. Use command/HTTP bridge mode if the existing service must remain the USB device owner."),
    ]
    add_table(doc, ["Task", "What to do"], rows, widths=[1.9, 4.7])

    add_heading(doc, "Troubleshooting Quick Guide", 2)
    rows = [
        ("No tray icon", "Client did not start for the interactive user.", "Check HKLM Run entry, Intune install status, and Event Viewer."),
        ("Toast says action failed", "Relay rejected request or Epiphan command failed.", "Check the returned message, relay logs, and room mapping."),
        ("Blue Kuando light", "Client received an error result.", "Confirm network access, certificate validity, and that the room is enabled."),
        ("F9 does not pause", "No active CMS event or wrong control mode.", "Confirm a CMS/Panopto event is running or paused on the Pearl."),
        ("F10 does nothing", "No running/paused event, mTLS mismatch, or recorder unavailable.", "Check POST /trigger response and Epiphan API reachability."),
        ("Light does not change", "USB light driver conflict or missing busylight_core support.", "Use direct mode only if the app owns the light; otherwise configure command or HTTP bridge."),
    ]
    add_table(doc, ["Symptom", "Likely cause", "First check"], rows, widths=[1.65, 2.35, 2.6], font_size=8.7)


def visuals(doc: Document) -> None:
    doc.add_section(WD_SECTION.NEW_PAGE)
    add_heading(doc, "Vision Images", 1)
    add_body(
        doc,
        "These visuals are for explaining the deployment to non-technical colleagues and for aligning AV, endpoint, "
        "network, and service-owner teams around the same mental model."
    )

    add_heading(doc, "Network And Hardware View", 2)
    add_picture(doc, NETWORK_IMAGE, Inches(6.7))
    caption(doc, "Figure 1. The lectern PC sends F9/F10 requests to the secure relay, which controls the mapped Epiphan Pearl and Panopto event.")

    doc.add_page_break()
    add_heading(doc, "Lecturer Experience View", 2)
    add_picture(doc, LECTURER_IMAGE, Inches(6.7))
    caption(doc, "Figure 2. The lecturer presses F9 or F10, sees a QUB-branded toast notification, and gets clear Kuando light feedback.")


def appendices(doc: Document) -> None:
    doc.add_section(WD_SECTION.NEW_PAGE)
    add_heading(doc, "Appendix A: Source Files To Know", 1)
    rows = [
        ("README.md", "Project overview and quick-start commands."),
        ("server/.env.example", "Template for relay secrets and runtime settings."),
        ("server/app/main.py", "FastAPI trigger endpoint and health checks."),
        ("server/scripts/manage_rooms.py", "Room mapping management command."),
        ("client/config/client.example.toml", "Client relay, certificate, hotkey, and indicator configuration."),
        ("client/run_client.py", "Package-safe entrypoint used by the PyInstaller build."),
        ("client/build_exe.py", "PyInstaller build command for the Windows executable."),
        ("client/install/install.ps1", "Intune install script and startup registration."),
        ("docs/QUICK_CHEATSHEET.md", "Plain-English steps, terms, addresses, and QUB roles."),
        ("docs/PROJECT_AUDIT.md", "Audit summary, applied improvements, and remaining QUB decisions."),
        ("docs/PRODUCTION_READINESS_CHECKLIST.md", "Owner-and-evidence checklist for pilot sign-off and wider rollout readiness."),
        ("docs/INTUNE_DEPLOYMENT.md", "Win32 app packaging and Intune deployment notes."),
        ("tools/requirements.txt", "Dependencies for rebuilding the DOCX/PDF handover files."),
    ]
    add_table(doc, ["File", "Purpose"], rows, widths=[2.2, 4.4])

    add_heading(doc, "Appendix B: Minimum Go-Live Checklist", 1)
    for item in [
        "Relay DNS and server certificate are live.",
        "mTLS client certificate validation is enforced at Nginx.",
        "TRUSTED_PROXY_CIDRS matches the Nginx or proxy source address seen by FastAPI.",
        "GET /trigger is rejected and shortcut actions use POST /trigger.",
        "Epiphan Operator credentials are stored only on the relay.",
        "Pilot room mapping is entered and verified.",
        "Client EXE is packaged with Intune and launches at user sign-in.",
        "F9 pause/resume and F10 stop pass in a live test event.",
        "Kuando light colours match the agreed states.",
        "Support process exists for disabling a room and rotating credentials.",
    ]:
        add_checkbox(doc, item)


def add_heading(doc: Document, text: str, level: int) -> None:
    p = doc.add_heading(text, level=level)
    if level == 1:
        add_bottom_border(p, QUB_GOLD)


def add_body(doc: Document, text: str) -> None:
    doc.add_paragraph(text)


def add_labelled_paragraph(doc: Document, label: str, text: str) -> None:
    p = doc.add_paragraph()
    run = p.add_run(f"{label}: ")
    run.bold = True
    run.font.color.rgb = rgb(QUB_BLUE)
    p.add_run(text)


def add_bullet(doc: Document, text: str) -> None:
    doc.add_paragraph(text, style="List Bullet")


def add_checkbox(doc: Document, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.add_run("[ ] ").bold = True
    p.add_run(text)


def add_code(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    shade_paragraph(p, PALE_GREY)
    for line_no, line in enumerate(text.splitlines()):
        if line_no:
            p.add_run("\n")
        run = p.add_run(line)
        run.font.name = "Consolas"
        run.font.size = Pt(8.5)
        run.font.color.rgb = rgb("1F2937")


def add_picture(doc: Document, image_path: Path, width) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(image_path), width=width)


def caption(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.italic = True
    run.font.size = Pt(9)
    run.font.color.rgb = rgb(MID_GREY)


def add_callout(doc: Document, title: str, body: str, fill: str) -> None:
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    set_cell_shading(cell, fill)
    set_cell_border(cell, QUB_BLUE)
    p = cell.paragraphs[0]
    run = p.add_run(title)
    run.bold = True
    run.font.color.rgb = rgb(QUB_BLUE)
    run.font.size = Pt(11)
    p.add_run("\n")
    body_run = p.add_run(body)
    body_run.font.size = Pt(9.5)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    doc.add_paragraph()


def add_table(doc: Document, headers: list[str], rows: list[tuple[str, ...]], widths: list[float], font_size: float = 9.2) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_widths(table, widths)

    for idx, text in enumerate(headers):
        cell = table.cell(0, idx)
        set_cell_shading(cell, QUB_BLUE)
        set_cell_border(cell, QUB_BLUE)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(text)
        run.bold = True
        run.font.color.rgb = rgb(WHITE)
        run.font.size = Pt(font_size)

    for row_index, row_values in enumerate(rows):
        row_cells = table.add_row().cells
        for idx, text in enumerate(row_values):
            cell = row_cells[idx]
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_border(cell, "D8DEE6")
            if row_index % 2 == 1:
                set_cell_shading(cell, "FAFBFC")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(str(text))
            run.font.size = Pt(font_size)
            run.font.color.rgb = rgb("111827")

    set_repeat_table_header(table.rows[0])
    for row in table.rows:
        set_row_cant_split(row)

    doc.add_paragraph()


def set_table_widths(table, widths: list[float]) -> None:
    for row in table.rows:
        for idx, width in enumerate(widths):
            row.cells[idx].width = Inches(width)


def set_repeat_table_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    header = tr_pr.find(qn("w:tblHeader"))
    if header is None:
        header = OxmlElement("w:tblHeader")
        tr_pr.append(header)
    header.set(qn("w:val"), "true")


def set_row_cant_split(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    if tr_pr.find(qn("w:cantSplit")) is None:
        tr_pr.append(OxmlElement("w:cantSplit"))


def add_colour_band(doc: Document, colour: str, height_twips: int) -> None:
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    set_cell_shading(cell, colour)
    cell.height = Pt(height_twips / 20)
    cell.paragraphs[0].add_run(" ")


def shade_paragraph(paragraph, fill: str) -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    p_pr.append(shd)


def add_bottom_border(paragraph, colour: str) -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    borders = p_pr.find(qn("w:pBdr"))
    if borders is None:
        borders = OxmlElement("w:pBdr")
        p_pr.append(borders)
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "8")
    bottom.set(qn("w:space"), "3")
    bottom.set(qn("w:color"), colour)
    borders.append(bottom)


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_border(cell, colour: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right"):
        tag = f"w:{edge}"
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "4")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), colour)


def rgb(hex_colour: str) -> RGBColor:
    value = hex_colour.replace("#", "")
    return RGBColor(int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16))


if __name__ == "__main__":
    main()
