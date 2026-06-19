from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    KeepTogether,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "QUB_Epiphan_Shortcut_Relay_Setup_and_Handover.pdf"
NETWORK_IMAGE = ROOT / "docs" / "assets" / "epiphan-network-architecture.png"
LECTURER_IMAGE = ROOT / "docs" / "assets" / "lecturer-experience.png"

QUB_BLUE = colors.HexColor("#002452")
QUB_RED = colors.HexColor("#b90e31")
QUB_GOLD = colors.HexColor("#fabd0f")
LIGHT_BLUE = colors.HexColor("#eaf1f8")
LIGHT_GOLD = colors.HexColor("#fff5d6")
LIGHT_RED = colors.HexColor("#f8e6ea")
PALE_GREY = colors.HexColor("#f4f6f8")
TEXT = colors.HexColor("#111827")
MID_GREY = colors.HexColor("#5d6673")
WHITE = colors.white


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(OUT),
        pagesize=A4,
        rightMargin=1.55 * cm,
        leftMargin=1.55 * cm,
        topMargin=1.45 * cm,
        bottomMargin=1.35 * cm,
        title="QUB Epiphan F9/F10 Shortcut Relay Setup and Handover Guide",
    )
    styles = make_styles()
    story: list = []

    cover(story, styles)
    quick_cheatsheet(story, styles)
    source_folder_map(story, styles)
    recommended_design_decisions(story, styles)
    brief(story, styles)
    qub_people_needed(story, styles)
    plain_english_glossary(story, styles)
    details(story, styles)
    setup(story, styles)
    testing(story, styles)
    support(story, styles)
    visuals(story, styles)
    appendix(story, styles)

    doc.build(story, onFirstPage=page_frame, onLaterPages=page_frame)
    print(OUT)


def make_styles():
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            "CoverTitle",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=27,
            leading=31,
            textColor=QUB_BLUE,
            alignment=TA_LEFT,
            spaceAfter=12,
        )
    )
    styles.add(
        ParagraphStyle(
            "Subtitle",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=15,
            leading=19,
            textColor=QUB_RED,
            spaceAfter=16,
        )
    )
    styles.add(
        ParagraphStyle(
            "H1Custom",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=20,
            textColor=QUB_BLUE,
            borderColor=QUB_GOLD,
            borderWidth=0,
            borderPadding=0,
            spaceBefore=10,
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            "H2Custom",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=12,
            leading=15,
            textColor=QUB_RED,
            spaceBefore=9,
            spaceAfter=5,
        )
    )
    styles.add(
        ParagraphStyle(
            "BodyCustom",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=9.4,
            leading=12.4,
            textColor=TEXT,
            spaceAfter=5,
        )
    )
    styles.add(
        ParagraphStyle(
            "Small",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=8,
            leading=10.2,
            textColor=TEXT,
        )
    )
    styles.add(
        ParagraphStyle(
            "Caption",
            parent=styles["BodyText"],
            fontName="Helvetica-Oblique",
            fontSize=8,
            leading=10,
            textColor=MID_GREY,
            alignment=TA_CENTER,
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            "CodeBlock",
            parent=styles["BodyText"],
            fontName="Courier",
            fontSize=7.6,
            leading=9.4,
            textColor=colors.HexColor("#1f2937"),
        )
    )
    return styles


def cover(story, styles) -> None:
    story.append(colour_band(17.0 * cm, 0.55 * cm, QUB_BLUE))
    story.append(Spacer(1, 0.4 * cm))
    story.append(Paragraph("QUB Epiphan F9/F10 Shortcut Relay", styles["CoverTitle"]))
    story.append(Paragraph("Setup and Handover Guide", styles["Subtitle"]))
    story.append(
        Paragraph(
            "<b>Purpose:</b> restore familiar F9/F10 recording controls for lecturers using Epiphan Pearl recorders, "
            "without storing Epiphan passwords or room hardware details on classroom PCs.",
            styles["BodyCustom"],
        )
    )
    story.append(
        callout(
            styles,
            "Plain English summary",
            "A small app sits quietly in the Windows system tray on each lectern PC. When a lecturer presses F9 or F10, "
            "the PC asks a secure central relay what to do. The relay knows which Epiphan recorder belongs to that room, "
            "checks the request is from the correct PC, then sends the pause/resume or stop command to the recorder. "
            "The lecturer sees a clear on-screen toast and the Kuando light changes colour.",
            LIGHT_BLUE,
        )
    )
    story.append(
        table(
            styles,
            ["Item", "Detail"],
            [
                ["Working name", "Epiphan Relay"],
                ["Audience", "AV support, classroom IT, endpoint management, infrastructure, and service owners"],
                ["Document type", "Deployment plan, setup checklist, and operational handover"],
                ["Client platform", "Windows lectern PCs, Python 3.11 app packaged as an Intune Win32 app"],
                ["Relay platform", "FastAPI service on a central Linux VM or container host"],
                ["Light colours", "Red = recording, yellow/orange = paused, grey = stopped/ready, blue = error"],
            ],
            [4.0 * cm, 12.7 * cm],
        )
    )
    story.append(PageBreak())


def quick_cheatsheet(story, styles) -> None:
    h1(story, styles, "Quick Cheat Sheet")
    story.append(
        callout(
            styles,
            "The one-sentence plan",
            "Put a small app on each lectern PC so F9/F10 feels normal for lecturers, but keep the sensitive Epiphan "
            "room addresses and passwords on a secure central relay instead of on the classroom computer.",
            LIGHT_BLUE,
        )
    )
    story.append(
        table(
            styles,
            ["Step", "What needs doing"],
            [
                ["1", "Choose one pilot room that is low risk but realistic."],
                ["2", "Collect the room PC name, Epiphan IP address, recorder ID, and certificate identity."],
                ["3", "Create the central relay address, TLS certificate, and mTLS client-certificate trust."],
                ["4", "Add the pilot room mapping to the relay database."],
                ["5", "Build and package the Windows client with Intune."],
                ["6", "Deploy to the pilot lectern PC and confirm the tray app starts at sign-in."],
                ["7", "Run a Panopto/CMS test recording, then test F9 pause/resume and F10 stop."],
                ["8", "Review support evidence and roll out in controlled batches only after pilot sign-off."],
            ],
            [1.6 * cm, 15.0 * cm],
        )
    )
    story.append(Paragraph("What the lecturer experiences", styles["H2Custom"]))
    story.append(
        bullet_list(
            styles,
            [
                "F9 pauses a running recording, resumes a paused recording, or starts a scheduled recording inside the agreed early-start window.",
                "F10 stops a running or paused recording.",
                "A short desktop notification confirms what happened.",
                "The Kuando light gives a simple status signal: red recording, yellow/orange paused, grey stopped/ready, blue error.",
            ],
        )
    )


def source_folder_map(story, styles) -> None:
    h1(story, styles, "Project Folder Map")
    story.append(
        Paragraph(
            "The parent Epiphan folder is intended to work as a portable project pack. Start with README.md, then use this map "
            "to route each part to the appropriate service area.",
            styles["BodyCustom"],
        )
    )
    story.append(
        table(
            styles,
            ["Path", "What it is for"],
            [
                ["README.md", "First file to read. Explains architecture, quick-start commands, controls, security notes, and project docs."],
                ["docs/QUB_Epiphan_Shortcut_Relay_Setup_and_Handover.docx", "Handover guide for explanation, sign-off, and technical onboarding."],
                ["docs/QUICK_CHEATSHEET.md", "Plain-English steps, terms, addresses, and QUB roles."],
                ["docs/PROJECT_AUDIT.md", "Audit summary, decisions already made, risks, and remaining QUB confirmation points."],
                ["docs/PRODUCTION_READINESS_CHECKLIST.md", "Owner-and-evidence checklist for pilot sign-off and wider rollout readiness."],
                ["docs/INTUNE_DEPLOYMENT.md", "Windows Intune packaging and deployment instructions for the lectern PC client."],
                ["docs/assets/", "Source images used by this handover document."],
                ["client/", "Windows tray app source code. This listens for F9/F10 and calls the relay."],
                ["client/run_client.py", "Package-safe entrypoint used by PyInstaller to launch the tray client."],
                ["client/config/client.example.toml", "Template for C:\\ProgramData\\QUB\\EpiphanShortcuts\\client.toml."],
                ["client/install/", "PowerShell installer, startup registration, and uninstall scripts for Intune packaging."],
                ["server/", "Central relay server source, hosted on the internal server or container host."],
                ["server/app/main.py", "FastAPI endpoints: health checks and POST /trigger."],
                ["server/deployment/nginx-mtls.conf", "Nginx TLS/mTLS config, including server certificate and client CA references."],
                ["server/.env.example", "Template for relay runtime settings and Epiphan Operator credentials; copy to server/.env on the host."],
                ["server/scripts/manage_rooms.py", "Command used to add, list, disable, or import room mappings."],
                ["tests/", "Automated tests for relay security, Epiphan control, client config, and light mapping."],
                ["tools/", "Scripts that regenerate this handover DOCX/PDF from source."],
                ["tools/requirements.txt", "Dependencies needed only when rebuilding generated handover documents."],
                ["requirements.txt / pytest.ini", "Top-level test dependencies and pytest configuration."],
            ],
            [5.4 * cm, 11.2 * cm],
            small=True,
        )
    )


def recommended_design_decisions(story, styles) -> None:
    h1(story, styles, "Recommended Best-Practice Decisions")
    story.append(
        Paragraph(
            "These are the recommended defaults to take into technical discussions: one clear campus relay, central secrets, "
            "strong device identity, and a pilot-first rollout.",
            styles["BodyCustom"],
        )
    )
    story.append(
        table(
            styles,
            ["Decision", "Recommendation", "Reason"],
            [
                ["Project name", "Use Epiphan Relay as the working name.", "Short, understandable, and accurate."],
                ["Relay address", "Use one campus-wide DNS name such as https://epiphan-relay.qub.ac.uk.", "Rooms do not need separate addresses; mappings identify the room."],
                ["Server location", "Ask for an internal Linux VM, managed container host, or Azure-hosted internal service.", "This is internal infrastructure, not a public Vercel-style site."],
                ["Certificates", "Use QUB PKI/certificate processes for server TLS and client device certificates.", "Certificates should come from institutional systems, not the app code."],
                ["Control mode", "Use cms_first for the pilot unless AV/Panopto says a room needs cms or legacy only.", "CMS/Panopto gives best pause/resume behaviour; legacy helps as fallback."],
                ["Kuando light", "Use direct busylight_core only if this app owns the USB light; otherwise use HTTP or command bridge.", "Avoids two apps competing for the same physical light."],
                ["Trigger API", "Use POST /trigger from the client; reject GET /trigger.", "F9/F10 changes recording state, so the API should not be cacheable or link-clickable."],
                ["Support trace", "Keep X-Correlation-ID in every client request.", "Lets support match classroom failures to relay logs."],
                ["Delay target", "Aim for normal response around 1-3 seconds, with a 5-second timeout.", "The pilot should test that F9/F10 feels acceptable at the lectern."],
                ["Rollout", "Pilot one low-risk room, then expand in controlled batches.", "Protects live teaching while mappings and certificates are validated."],
            ],
            [3.2 * cm, 6.4 * cm, 7.0 * cm],
            small=True,
        )
    )
    story.append(
        callout(
            styles,
            "Suggested wording",
            "The proposed Epiphan Relay pilot needs a small internal Docker-based relay service that lectern PCs can call securely, "
            "and that can reach Epiphan devices on the AV network. The key points to confirm are the standard QUB hosting platform, "
            "DNS name, certificate route, firewall route, and pilot-room data source.",
            LIGHT_GOLD,
        )
    )


def brief(story, styles) -> None:
    h1(story, styles, "What Has Been Created")
    story.append(
        Paragraph(
            "This system has two main parts: a small app on the lectern PC and a central relay server. "
            "The PC app is deliberately simple; all sensitive details are held centrally.",
            styles["BodyCustom"],
        )
    )
    story.append(
        table(
            styles,
            ["Part", "What it does"],
            [
                ["Windows tray client", "Runs silently, listens for F9/F10, shows a QUB-branded toast, and updates the Kuando light."],
                ["Secure relay server", "Checks PC identity, looks up the room recorder, and sends the correct Epiphan command."],
                ["Room mapping database", "Lists each computer name, Epiphan IP, recorder ID, control mode, and expected certificate identity."],
                ["Deployment tooling", "Docker/Nginx for the relay, PowerShell/PyInstaller for Windows, and Intune guidance."],
                ["Test coverage", "Automated checks for relay security, Epiphan commands, client configuration, and light mapping."],
            ],
            [4.1 * cm, 12.6 * cm],
        )
    )
    story.append(
        callout(
            styles,
            "Why this is safer",
            "The classroom PC never stores Epiphan IP addresses, recorder IDs, usernames, or passwords. "
            "Those details stay on the secured relay, where they can be changed centrally.",
            LIGHT_GOLD,
        )
    )
    h1(story, styles, "Roles And Responsibilities")
    story.append(
        table(
            styles,
            ["Owner", "Responsibility"],
            [
                ["AV/Panopto owner", "Confirms room recording workflow, validates F9/F10 behaviour, and signs off pilot rooms."],
                ["Endpoint/Intune admin", "Builds the client package, deploys certificates/configuration, and assigns the app."],
                ["Infrastructure admin", "Hosts DNS, TLS, Nginx mTLS, firewall rules, relay container, and monitoring."],
                ["Epiphan administrator", "Creates the Operator account, confirms recorder IDs, and checks firmware/API availability."],
                ["Service desk", "Uses the test checklist and troubleshooting guide for first-line support."],
            ],
            [4.2 * cm, 12.5 * cm],
        )
    )


def qub_people_needed(story, styles) -> None:
    h1(story, styles, "QUB Service Areas To Involve")
    story.append(
        Paragraph(
            "This section identifies the service areas likely to be needed for a pilot. The actual QUB contacts can be confirmed "
            "through the normal service, governance, or change-management routes.",
            styles["BodyCustom"],
        )
    )
    story.append(
        table(
            styles,
            ["Role or team", "What is needed from them"],
            [
                ["AV/Panopto service owner", "Confirm workflow, pilot room, test session, lecturer experience, and final sign-off."],
                ["Epiphan administrator or AV engineer", "Provide Epiphan IPs, recorder IDs, firmware/API confirmation, and the Operator account."],
                ["Endpoint/Intune administrator", "Package and deploy the Windows client, confirm startup behaviour, and manage configuration."],
                ["Network/DNS administrator", "Create relay DNS and firewall paths between lectern PCs, the relay, and Epiphan devices."],
                ["PKI/certificate administrator", "Provide the server certificate and trusted client-certificate chain for lectern PCs."],
                ["Infrastructure/Linux administrator", "Host Docker, Nginx, FastAPI, backups, service restart, patching, and monitoring."],
                ["Information security", "Review mTLS, credential storage, firewall exposure, logs, and administrative access."],
                ["Service desk/classroom support", "Own first-line checks, escalation, and room-disable process."],
                ["Change/release manager", "Protect teaching delivery by scheduling the pilot and phased rollout."],
            ],
            [4.8 * cm, 11.8 * cm],
            small=True,
        )
    )


def plain_english_glossary(story, styles) -> None:
    h1(story, styles, "Plain-English Terms And Addresses")
    story.append(
        table(
            styles,
            ["Term", "Meaning"],
            [
                ["Relay", "The safe middleman that receives F9/F10 requests and talks to the correct Epiphan."],
                ["Relay URL", "The web address of the relay, for example https://epiphan-relay.qub.ac.uk."],
                ["DNS name", "A readable server name so PCs do not need a hard-coded raw IP address."],
                ["TLS certificate", "The padlock proof that the relay address is genuine."],
                ["mTLS", "Mutual TLS: the relay proves itself to the PC, and the PC proves itself to the relay."],
                ["Client certificate", "The proof installed on the lectern PC so the relay can trust it."],
                ["Certificate subject", "A name inside the certificate, often containing the Windows computer name."],
                ["Certificate serial", "A unique certificate number; usually stronger than relying only on a name."],
                ["Epiphan IP address", "The network address of the physical Epiphan Pearl device in a room."],
                ["Recorder ID", "The specific recording channel inside the Epiphan device."],
                ["CMS event", "The scheduled Panopto-style recording event controlled through the Epiphan API."],
                ["Legacy control", "Older Epiphan recorder commands; useful as fallback, but CMS event control is preferred."],
                ["Intune", "Microsoft's endpoint deployment tool used to install the client app on lectern PCs."],
                ["Kuando light", "The room status light: red recording, yellow/orange paused, grey ready/stopped, blue error."],
            ],
            [4.2 * cm, 12.4 * cm],
            small=True,
        )
    )


def details(story, styles) -> None:
    h1(story, styles, "Details To Collect Before Setup")
    story.append(Paragraph("Populate this table before the build. Missing details here are the usual cause of deployment delays.", styles["BodyCustom"]))
    story.append(
        table(
            styles,
            ["Detail", "What to record", "Where it is added"],
            [
                ["Relay DNS name", "Example: epiphan-relay.qub.ac.uk", "Nginx TLS certificate and client relay_url"],
                ["Relay host or VM", "Linux VM/container host, IP, owner", "Docker Compose deployment"],
                ["Server TLS certificate", "Certificate and private key for relay DNS", "deployment/certs/server.crt and server.key"],
                ["Client CA certificate", "CA that issues lectern PC certificates", "deployment/certs/qub-client-ca.crt"],
                ["Trusted proxy CIDR/IP", "Proxy source FastAPI should trust for forwarded mTLS headers", "server/.env TRUSTED_PROXY_CIDRS"],
                ["Epiphan Operator username", "Operator-level API account", "server/.env EPIPHAN_USERNAME"],
                ["Epiphan Operator password", "Password stored only on relay", "server/.env EPIPHAN_PASSWORD"],
                ["Room computer names", "Examples: QUB-LEC-LANY101", "SQLite computer_name"],
                ["Epiphan IP per room", "Pearl address on AV network", "SQLite epiphan_ip"],
                ["Recorder ID per room", "Recorder/channel ID", "SQLite epiphan_recorder_id"],
                ["Certificate subject/serial", "Expected machine certificate identity", "SQLite expected_client_subject or serial"],
                ["Control mode", "cms, cms_first, or legacy", "SQLite control_mode"],
                ["Kuando light approach", "Direct, command bridge, HTTP bridge, or disabled", "client.toml [indicator]"],
                ["Pilot room", "One low-risk room for testing", "Deployment and acceptance test"],
            ],
            [3.4 * cm, 6.2 * cm, 7.0 * cm],
            small=True,
        )
    )
    story.append(
        callout(
            styles,
            "Important Kuando note",
            "If Panopto's existing light service already has exclusive control of the USB Kuando light, do not allow two "
            "independent apps to control the same light. Either use this client as the light controller, or configure a command/HTTP bridge.",
            LIGHT_RED,
        )
    )


def setup(story, styles) -> None:
    h1(story, styles, "Setup Order")
    steps = [
        ("1. Confirm the pilot room and service owners", "Choose one room, one Epiphan recorder, one lectern PC, and named support owners.", "Record PC name, Epiphan IP, recorder ID, test session, and Kuando behaviour.", "Pilot details are agreed by AV, endpoint, and infrastructure owners."),
        ("2. Prepare the relay host", "Allocate a Linux VM/container host that can reach the Epiphan devices.", "Copy the server folder or deploy from source control.", "Host can reach the test Epiphan device and exposes only Nginx on TCP 443."),
        ("3. Configure DNS, TLS, and mTLS", "Create relay DNS and issue server TLS certificate. Export the client CA.", "Place certificates as server.crt, server.key, and qub-client-ca.crt.", "TLS is valid and Nginx rejects requests without a client certificate."),
        ("4. Configure relay secrets", "Copy server/.env.example to server/.env and populate settings.", "Add EPIPHAN_USERNAME, EPIPHAN_PASSWORD, DATABASE_URL, EPIPHAN_USE_HTTPS, EPIPHAN_VERIFY_TLS, EVENT_START_GRACE_SECONDS, REQUIRE_MTLS, and TRUSTED_PROXY_CIDRS once the proxy source is known.", ".env is not committed and is readable only by the service account."),
        ("5. Initialise the relay database", "Run init_db.py and add the pilot room mapping.", "Use manage_rooms.py add with PC name, Epiphan IP, recorder ID, control mode, and certificate identity.", "manage_rooms.py list shows the pilot room as enabled."),
        ("6. Start the relay stack", "Start FastAPI and Nginx using Docker Compose.", "Run docker compose up -d from the server folder.", "/healthz and /readyz return ok through the protected endpoint."),
        ("7. Build the Windows client executable", "Install client requirements and run the PyInstaller build script.", "Run python build_exe.py from the client folder.", "dist/QUB-Epiphan-Shortcuts.exe exists and starts with valid client.toml."),
        ("8. Prepare the Intune package", "Copy the EXE and install scripts into an Intune source folder.", "Use install.ps1 with RelayUrl, certificate paths, and indicator settings.", ".intunewin uploads and has a file detection rule for the EXE."),
        ("9. Deploy to the pilot PC", "Assign the app to the pilot lectern PC and confirm its machine certificate is present.", "Check client.toml under C:\\ProgramData\\QUB\\EpiphanShortcuts.", "The tray app runs for the interactive user, not as a service."),
        ("10. Run end-to-end classroom tests", "Start a Panopto/CMS test recording path, then press F9 and F10.", "Watch the toast, Kuando light, relay logs, and recorder state.", "All acceptance checks pass before wider rollout."),
        ("11. Roll out in controlled batches", "Add more room mappings and deploy to a small cluster before wider release.", "Use CSV import once the pilot process is stable.", "No unsupported rooms receive the client until mapping and certificate identity are present."),
    ]
    for title, action, add_where, proof in steps:
        story.append(KeepTogether([Paragraph(title, styles["H2Custom"]), labelled(styles, "Action", action), labelled(styles, "Add or configure", add_where), labelled(styles, "Proof before moving on", proof), Spacer(1, 3)]))

    h1(story, styles, "Command Examples")
    story.append(code(styles, """# Initialise database
cd server
python scripts/init_db.py

# Add one pilot room mapping
python scripts/manage_rooms.py add ^
  --computer-name QUB-LEC-LANY101 ^
  --epiphan-ip 10.10.20.30 ^
  --recorder-id 1 ^
  --control-mode cms_first ^
  --expected-subject "CN=QUB-LEC-LANY101"

# Check mappings and start relay
python scripts/manage_rooms.py list
docker compose up -d"""))
    story.append(code(styles, """# Client configuration example
relay_url = "https://epiphan-relay.qub.ac.uk"
request_timeout_seconds = 5
verify_tls = true
client_cert_path = "C:\\ProgramData\\QUB\\EpiphanShortcuts\\certs\\client.pem"
client_key_path = "C:\\ProgramData\\QUB\\EpiphanShortcuts\\certs\\client.key"

[indicator]
enabled = true
driver = "busylight_core"
blink_on_change = true"""))


def testing(story, styles) -> None:
    story.append(PageBreak())
    h1(story, styles, "Testing And Acceptance")
    story.append(
        table(
            styles,
            ["Test", "How to run it", "Pass result"],
            [
                ["Relay health", "Open /healthz through relay DNS.", "Returns {status: ok}."],
                ["Relay readiness", "Open /readyz with valid client certificate.", "Returns ok after .env and database are configured."],
                ["mTLS rejection", "Try POST /trigger without a valid certificate.", "Request is rejected."],
                ["Proxy source rejection", "Spoof mTLS headers from outside TRUSTED_PROXY_CIDRS.", "Relay returns not_authorised."],
                ["Method rejection", "Call GET /trigger.", "Relay returns method not allowed."],
                ["Unknown PC rejection", "Call POST /trigger with an unmapped computer name.", "Relay returns not_mapped."],
                ["Certificate mismatch", "Use a certificate identity that does not match the PC.", "Relay returns not_authorised."],
                ["F9 pause", "Start a CMS/Panopto event and press F9.", "Recording pauses, toast says Recording Paused, light turns yellow/orange."],
                ["F9 resume", "Press F9 again while paused.", "Recording resumes, toast says Recording Resumed/Started, light turns red."],
                ["F10 stop", "Press F10 during running or paused event.", "Recording stops, toast says Recording Stopped, light goes grey/off."],
                ["Error visibility", "Disconnect relay or disable mapping during controlled test.", "Toast shows failed action and light turns blue."],
                ["No secrets on PC", "Inspect client.toml and installation folder.", "No Epiphan IP, recorder ID, username, or password is present."],
            ],
            [3.2 * cm, 6.3 * cm, 7.1 * cm],
            small=True,
        )
    )
    story.append(Paragraph("Pilot sign-off criteria", styles["H2Custom"]))
    story.append(
        bullet_list(
            styles,
            [
                "Lecturer can press F9/F10 without opening Epiphan or Panopto admin tools.",
                "Toast notification is visible and understandable from normal lectern use.",
                "Kuando light matches red, yellow/orange, grey, and blue states.",
                "Relay logs show the correct computer name and action without exposing the Epiphan password.",
                "Service desk knows how to disable a room mapping.",
            ],
        )
    )


def support(story, styles) -> None:
    h1(story, styles, "Support And Ongoing Operation")
    story.append(
        table(
            styles,
            ["Task", "What to do"],
            [
                ["Add a new room", "Run manage_rooms.py add or import-csv, then deploy the client through Intune."],
                ["Disable a room quickly", "Run manage_rooms.py disable --computer-name NAME."],
                ["Change Epiphan password", "Update server/.env or secret store, then restart the relay container."],
                ["Replace certificates", "Update Nginx certificate files and restart Nginx."],
                ["Investigate failed F9/F10", "Check client toast, Kuando colour, relay error, room mapping, mTLS identity, and Epiphan state."],
                ["Existing Panopto light conflict", "Use one USB device owner, or configure command/HTTP bridge mode."],
            ],
            [4.4 * cm, 12.2 * cm],
        )
    )
    story.append(
        table(
            styles,
            ["Symptom", "Likely cause", "First check"],
            [
                ["No tray icon", "Client did not start for interactive user.", "HKLM Run entry, Intune install status, Event Viewer."],
                ["Toast says action failed", "Relay rejected request or Epiphan command failed.", "Returned message, relay logs, room mapping."],
                ["Blue Kuando light", "Client received an error result.", "Network access, certificate validity, enabled mapping."],
                ["F9 does not pause", "No active CMS event or wrong mode.", "Confirm CMS/Panopto event is running or paused."],
                ["F10 does nothing", "No active event, mTLS mismatch, or recorder unavailable.", "Check POST /trigger response and Epiphan reachability."],
                ["Light does not change", "USB light driver conflict or missing driver.", "Use direct mode only if this app owns the light."],
            ],
            [3.7 * cm, 5.7 * cm, 7.2 * cm],
            small=True,
        )
    )


def visuals(story, styles) -> None:
    story.append(PageBreak())
    h1(story, styles, "Vision Images")
    story.append(Paragraph("These visuals explain the deployment to non-technical colleagues and align AV, endpoint, network, and service-owner teams.", styles["BodyCustom"]))
    story.append(Paragraph("Network and hardware view", styles["H2Custom"]))
    story.append(scale_image(NETWORK_IMAGE, 16.7 * cm))
    story.append(Paragraph("Figure 1. The lectern PC sends F9/F10 requests to the secure relay, which controls the mapped Epiphan Pearl and Panopto event.", styles["Caption"]))
    story.append(PageBreak())
    story.append(Paragraph("Lecturer experience view", styles["H2Custom"]))
    story.append(scale_image(LECTURER_IMAGE, 16.7 * cm))
    story.append(Paragraph("Figure 2. The lecturer presses F9 or F10, sees a toast notification, and gets clear Kuando light feedback.", styles["Caption"]))


def appendix(story, styles) -> None:
    story.append(PageBreak())
    h1(story, styles, "Appendix A: Source Files To Know")
    story.append(
        table(
            styles,
            ["File", "Purpose"],
            [
                ["README.md", "Project overview and quick-start commands."],
                ["server/.env.example", "Template for relay secrets and runtime settings."],
                ["server/app/main.py", "FastAPI trigger endpoint and health checks."],
                ["server/scripts/manage_rooms.py", "Room mapping management command."],
                ["client/config/client.example.toml", "Client relay, certificate, hotkey, and indicator configuration."],
                ["client/run_client.py", "Package-safe entrypoint used by the PyInstaller build."],
                ["client/build_exe.py", "PyInstaller build command for the Windows executable."],
                ["client/install/install.ps1", "Intune install script and startup registration."],
                ["docs/QUICK_CHEATSHEET.md", "Plain-English steps, terms, addresses, and QUB roles."],
                ["docs/PROJECT_AUDIT.md", "Audit summary, applied improvements, and remaining QUB decisions."],
                ["docs/PRODUCTION_READINESS_CHECKLIST.md", "Owner-and-evidence checklist for pilot sign-off and wider rollout readiness."],
                ["docs/INTUNE_DEPLOYMENT.md", "Win32 app packaging and Intune deployment notes."],
                ["tools/requirements.txt", "Dependencies for rebuilding DOCX/PDF handover files."],
            ],
            [5.6 * cm, 11.0 * cm],
        )
    )
    h1(story, styles, "Appendix B: Minimum Go-Live Checklist")
    story.append(
        bullet_list(
            styles,
            [
                "[ ] Relay DNS and server certificate are live.",
                "[ ] mTLS client certificate validation is enforced at Nginx.",
                "[ ] TRUSTED_PROXY_CIDRS matches the Nginx or proxy source address seen by FastAPI.",
                "[ ] GET /trigger is rejected and shortcut actions use POST /trigger.",
                "[ ] Epiphan Operator credentials are stored only on the relay.",
                "[ ] Pilot room mapping is entered and verified.",
                "[ ] Client EXE is packaged with Intune and launches at user sign-in.",
                "[ ] F9 pause/resume and F10 stop pass in a live test event.",
                "[ ] Kuando light colours match agreed states.",
                "[ ] Support process exists for disabling rooms and rotating credentials.",
            ],
        )
    )
    h1(story, styles, "Document Sharing Option")
    story.append(Paragraph("Use the PDF for controlled distribution and the DOCX for collaborative editing where appropriate. If a shared editing copy is needed, upload the DOCX through the approved QUB document-sharing route.", styles["BodyCustom"]))


def h1(story, styles, text: str) -> None:
    story.append(Paragraph(text, styles["H1Custom"]))
    story.append(colour_band(16.8 * cm, 0.05 * cm, QUB_GOLD))
    story.append(Spacer(1, 4))


def table(styles, headers, rows, widths, small: bool = False):
    data = [[Paragraph(f"<b>{h}</b>", header_style(styles)) for h in headers]]
    style_name = "Small" if small else "BodyCustom"
    for row in rows:
        data.append([Paragraph(str(cell), styles[style_name]) for cell in row])
    tbl = Table(data, colWidths=widths, hAlign="CENTER", repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), QUB_BLUE),
                ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
                ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#d8dee6")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#fafbfc")]),
            ]
        )
    )
    return KeepTogether([tbl, Spacer(1, 8)])


def header_style(styles):
    return ParagraphStyle(
        "HeaderInline",
        parent=styles["Small"],
        fontName="Helvetica-Bold",
        textColor=WHITE,
        fontSize=8.7,
        leading=10.4,
    )


def callout(styles, title, body, fill):
    tbl = Table(
        [[Paragraph(f"<b>{title}</b><br/>{body}", styles["BodyCustom"])]],
        colWidths=[16.6 * cm],
        hAlign="CENTER",
    )
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), fill),
                ("BOX", (0, 0), (-1, -1), 0.8, QUB_BLUE),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    return KeepTogether([tbl, Spacer(1, 8)])


def labelled(styles, label, value):
    return Paragraph(f"<b><font color='#002452'>{label}:</font></b> {value}", styles["BodyCustom"])


def code(styles, text):
    tbl = Table([[Paragraph(text.replace("\n", "<br/>"), styles["CodeBlock"])]], colWidths=[16.6 * cm])
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), PALE_GREY),
                ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#d8dee6")),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return KeepTogether([tbl, Spacer(1, 8)])


def bullet_list(styles, items):
    return ListFlowable(
        [ListItem(Paragraph(item, styles["BodyCustom"]), bulletColor=QUB_RED) for item in items],
        bulletType="bullet",
        start="circle",
        leftIndent=14,
    )


def colour_band(width, height, colour):
    tbl = Table([[""]], colWidths=[width], rowHeights=[height])
    tbl.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colour), ("BOX", (0, 0), (-1, -1), 0, colour)]))
    return tbl


def scale_image(path: Path, width):
    img = Image(str(path))
    ratio = width / img.drawWidth
    img.drawWidth = width
    img.drawHeight = img.drawHeight * ratio
    img.hAlign = "CENTER"
    return img


def page_frame(canvas, doc) -> None:
    canvas.saveState()
    canvas.setFillColor(QUB_BLUE)
    canvas.rect(0, A4[1] - 0.45 * cm, A4[0], 0.45 * cm, stroke=0, fill=1)
    canvas.setFillColor(QUB_RED)
    canvas.rect(0, 0, A4[0], 0.22 * cm, stroke=0, fill=1)
    canvas.setFillColor(QUB_GOLD)
    canvas.rect(A4[0] - 3.8 * cm, 0, 3.8 * cm, 0.22 * cm, stroke=0, fill=1)
    canvas.setFillColor(MID_GREY)
    canvas.setFont("Helvetica", 7.5)
    canvas.drawRightString(A4[0] - 1.55 * cm, 0.55 * cm, f"Page {doc.page}")
    canvas.restoreState()


if __name__ == "__main__":
    main()
