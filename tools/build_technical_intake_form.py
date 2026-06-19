from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "QUB_Epiphan_Technical_Intake_Form.docx"

QUB_BLUE = "002452"
QUB_RED = "B90E31"
QUB_GOLD = "FABD0F"
LIGHT_BLUE = "EAF1F8"
LIGHT_GOLD = "FFF5D6"
LIGHT_RED = "F8E6EA"
PALE_GREY = "F4F6F8"
WHITE = "FFFFFF"
INK = "111827"


def main() -> None:
    doc = Document()
    configure_document(doc)
    cover(doc)
    how_to_use(doc)
    contact_section(doc)
    relay_hosting(doc)
    relay_address(doc)
    network_firewall(doc)
    certificates(doc)
    epiphan_panopto(doc)
    room_mapping(doc)
    intune_client(doc)
    kuando_light(doc)
    pilot_testing(doc)
    support_section(doc)
    answer_mapping(doc)
    typical_questions(doc)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(OUT)


def configure_document(doc: Document) -> None:
    section = doc.sections[0]
    section.top_margin = Cm(1.5)
    section.bottom_margin = Cm(1.4)
    section.left_margin = Cm(1.7)
    section.right_margin = Cm(1.7)

    styles = doc.styles
    styles["Normal"].font.name = "Aptos"
    styles["Normal"].font.size = Pt(10.5)
    styles["Normal"].paragraph_format.space_after = Pt(6)
    styles["Normal"].paragraph_format.line_spacing = 1.1

    for name, size, colour, before, after in [
        ("Title", 24, QUB_BLUE, 0, 6),
        ("Heading 1", 15, QUB_BLUE, 12, 5),
        ("Heading 2", 12, QUB_RED, 8, 4),
        ("Heading 3", 11, QUB_BLUE, 6, 3),
    ]:
        style = styles[name]
        style.font.name = "Aptos Display"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = rgb(colour)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)


def cover(doc: Document) -> None:
    add_colour_band(doc, QUB_BLUE, 320)
    title = doc.add_paragraph()
    title.style = "Title"
    title.add_run("QUB Epiphan Relay\n").bold = True
    subtitle = title.add_run("Technical Data Collection Form")
    subtitle.font.size = Pt(16)
    subtitle.font.color.rgb = rgb(QUB_RED)

    add_body(
        doc,
        "Use this form to collect the information needed to move the F9/F10 shortcut relay from project pack to pilot.",
    )
    add_callout(
        doc,
        "Plain-English version",
        "The lectern PC sends a small F9/F10 request to a secure relay. The relay checks the PC is trusted, looks up the correct Epiphan Pearl for that room, then sends the recording command.",
        LIGHT_BLUE,
    )
    meta = [
        ("Project", "QUB Epiphan F9/F10 Shortcut Relay"),
        ("Use", "Pilot data collection and technical handover"),
        ("Important rule", "Do not place live passwords or private keys in this form"),
        ("Status", "Complete by service area, then return to the project owner"),
    ]
    add_table(doc, ["Item", "Detail"], meta, widths=[1.7, 4.8])


def how_to_use(doc: Document) -> None:
    add_heading(doc, "How To Use This Form", 1)
    for item in [
        "Fill in only the sections your team owns.",
        "Write unknown where the answer is not yet confirmed.",
        "Do not paste live passwords, private keys, or certificate private-key material into this document.",
        "Use the room mapping table for pilot rooms first; wider rollout can be added later by CSV/import.",
        "Return the completed form so the relay configuration, room mappings, Intune install command, and support docs can be updated.",
    ]:
        add_bullet(doc, item)


def contact_section(doc: Document) -> None:
    add_heading(doc, "Who Completed This Form", 1)
    rows = [
        ("Team or service area", ""),
        ("Main contact", ""),
        ("Email or Teams contact", ""),
        ("Date completed", ""),
        ("Pilot, wider rollout, or both?", ""),
    ]
    add_table(doc, ["Field", "Answer"], rows, widths=[2.2, 4.3], response_rows=True)


def relay_hosting(doc: Document) -> None:
    add_heading(doc, "1. Relay Hosting", 1)
    add_body(doc, "For Infrastructure, Cloud, or Server teams.")
    rows = [
        ("Where should the relay run? Internal VM, Azure VM, container host, or other?", ""),
        ("If Azure is proposed, will it have private network access back to the AV/Epiphan network?", ""),
        ("Proposed server or VM name", ""),
        ("Operating system or platform", ""),
        ("Who will patch and maintain it?", ""),
        ("Who will monitor it?", ""),
        ("Backup approach for the relay database and config", ""),
        ("Any restrictions on Docker or containers?", ""),
    ]
    add_table(doc, ["Question", "Answer"], rows, widths=[3.8, 2.7], response_rows=True)


def relay_address(doc: Document) -> None:
    add_heading(doc, "2. Relay Address And DNS", 1)
    add_body(doc, "For Network/DNS or Infrastructure teams.")
    rows = [
        ("Final relay DNS name, for example epiphan-relay.qub.ac.uk", ""),
        ("Is the DNS name internal only or externally visible?", ""),
        ("Who owns DNS changes for this address?", ""),
        ("Expected IP address or load balancer address", ""),
        ("Is a load balancer or reverse proxy required in front of Nginx?", ""),
    ]
    add_table(doc, ["Question", "Answer"], rows, widths=[3.8, 2.7], response_rows=True)


def network_firewall(doc: Document) -> None:
    add_heading(doc, "3. Network And Firewall Rules", 1)
    add_body(doc, "For Network/Security teams.")
    rows = [
        ("Lectern PCs to relay on TCP 443 allowed?", ""),
        ("Relay to Epiphan Pearl devices allowed?", ""),
        ("Which ports are allowed from relay to Pearl devices? HTTP 80, HTTPS 443, or both?", ""),
        ("Should lectern PCs be blocked from talking directly to the Pearls for this shortcut system?", ""),
        ("If Azure is used, what private route/VPN/ExpressRoute connects Azure to the AV network?", ""),
        ("Any network zones or firewall names involved?", ""),
        ("Confirmed trusted proxy source IP/CIDR for TRUSTED_PROXY_CIDRS", ""),
    ]
    add_table(doc, ["Required route", "Answer"], rows, widths=[3.9, 2.6], response_rows=True)


def certificates(doc: Document) -> None:
    add_heading(doc, "4. Certificates And Device Identity", 1)
    add_body(doc, "For PKI, Endpoint, Infrastructure, and Security teams.")
    rows = [
        ("Who provides the server TLS certificate for the relay DNS name?", ""),
        ("Server certificate source or process", ""),
        ("Who provides the client/device certificates for lectern PCs?", ""),
        ("Client certificate CA file to trust at Nginx", ""),
        ("Will the Windows client use certificate files, Windows certificate store, or another managed method?", ""),
        ("If files are used, where will Intune place the client certificate and key?", ""),
        ("Preferred room identity check: certificate subject, certificate serial, or both?", ""),
        ("Any certificate renewal process to document?", ""),
    ]
    add_table(doc, ["Question", "Answer"], rows, widths=[3.9, 2.6], response_rows=True)


def epiphan_panopto(doc: Document) -> None:
    add_heading(doc, "5. Epiphan Pearl And Panopto/CMS Details", 1)
    add_body(doc, "For AV, Epiphan, or Panopto support teams.")
    rows = [
        ("Epiphan model or models in scope, for example Pearl Mini, Pearl 2, Pearl Nano", ""),
        ("Firmware version or approved firmware range", ""),
        ("Is the Pearl REST API enabled and reachable from the relay?", ""),
        ("Should the relay use HTTPS to the Pearls?", ""),
        ("Should the relay verify Pearl TLS certificates?", ""),
        ("Who will create the Epiphan Operator account?", ""),
        ("Where will the Operator password be stored? Relay .env or approved secret store?", ""),
        ("Is cms_first the right default control mode for pilot rooms?", ""),
        ("Are any rooms expected to need legacy mode?", ""),
        ("Any known Panopto/CMS event behaviour to watch for?", ""),
    ]
    add_table(doc, ["Question", "Answer"], rows, widths=[3.9, 2.6], response_rows=True)


def room_mapping(doc: Document) -> None:
    add_heading(doc, "6. Room Mapping Table", 1)
    add_body(doc, "Add one row per pilot room first. More rows can be added later for wider rollout.")
    headers = [
        "Room",
        "Lectern PC name",
        "Epiphan IP/address",
        "Recorder ID",
        "Control mode",
        "Certificate subject or serial",
        "Pilot?",
        "Notes",
    ]
    rows = [["", "", "", "", "cms_first", "", "Yes / No", ""] for _ in range(8)]
    add_table(doc, headers, rows, widths=[0.75, 1.25, 1.2, 0.75, 0.9, 1.4, 0.65, 0.85], font_size=8.0, response_rows=True)


def intune_client(doc: Document) -> None:
    add_heading(doc, "7. Windows Client And Intune Deployment", 1)
    add_body(doc, "For Endpoint/Intune teams.")
    rows = [
        ("Who will build the Windows client EXE?", ""),
        ("Who will create the Intune Win32 app package?", ""),
        ("Test device group for pilot deployment", ""),
        ("Production device group or staged rollout plan", ""),
        ("Confirmed install path", r"C:\Program Files\QUB\EpiphanShortcuts"),
        ("Confirmed config path", r"C:\ProgramData\QUB\EpiphanShortcuts\client.toml"),
        ("Confirmed startup method", "HKLM Run entry for interactive user session"),
        ("Detection rule to use in Intune", "File exists: QUB-Epiphan-Shortcuts.exe"),
        ("Any endpoint restrictions on global hotkeys, tray apps, or PyInstaller apps?", ""),
    ]
    add_table(doc, ["Question", "Answer"], rows, widths=[3.7, 2.8], response_rows=True)


def kuando_light(doc: Document) -> None:
    add_heading(doc, "8. Kuando Light Approach", 1)
    add_body(doc, "For AV/Panopto and Endpoint teams.")
    rows = [
        ("Are Kuando lights present in the pilot rooms?", ""),
        ("Does an existing Panopto light service already control the USB light?", ""),
        ("Preferred approach: direct, command bridge, HTTP bridge, or disabled", ""),
        ("If command bridge, what command should the client call?", ""),
        ("If HTTP bridge, what local URL should the client call?", ""),
        ("Confirmed colour meaning: red recording, yellow/orange paused, grey stopped, blue error", "Yes / No"),
    ]
    add_table(doc, ["Question", "Answer"], rows, widths=[3.9, 2.6], response_rows=True)


def pilot_testing(doc: Document) -> None:
    add_heading(doc, "9. Pilot Test Plan", 1)
    rows = [
        ("Relay health check", "", "/healthz returns ok", ""),
        ("Relay readiness check", "", "/readyz returns ok", ""),
        ("Request without certificate is rejected", "", "Relay/Nginx rejects it", ""),
        ("Spoofed mTLS headers outside trusted proxy source are rejected", "", "Relay rejects request", ""),
        ("GET /trigger is rejected", "", "Relay returns method not allowed", ""),
        ("Wrong PC or wrong certificate is rejected", "", "Relay returns not authorised", ""),
        ("F9 pauses a running event", "", "Recording pauses", ""),
        ("F9 resumes a paused event", "", "Recording resumes", ""),
        ("F10 stops a running or paused event", "", "Recording stops", ""),
        ("Kuando light shows agreed colours", "", "Colours match support guidance", ""),
        ("Support team can disable a room mapping", "", "Disabled room is blocked", ""),
    ]
    add_table(doc, ["Test", "Owner", "Pass result", "Result"], rows, widths=[2.1, 1.25, 2.1, 1.05], font_size=8.5, response_rows=True)


def support_section(doc: Document) -> None:
    add_heading(doc, "10. Service Desk And Support", 1)
    rows = [
        ("First-line support owner", ""),
        ("Escalation route if F9/F10 fails", ""),
        ("Who can disable a room quickly?", ""),
        ("Who can update room mappings?", ""),
        ("Who can restart the relay?", ""),
        ("Who can rotate the Epiphan Operator password?", ""),
        ("Where should support logs or correlation IDs be checked?", ""),
    ]
    add_table(doc, ["Question", "Answer"], rows, widths=[3.6, 2.9], response_rows=True)


def answer_mapping(doc: Document) -> None:
    add_heading(doc, "How The Answers Update The Project", 1)
    rows = [
        ("Relay DNS name", "Client install command and client.toml"),
        ("Epiphan Operator username/password", "Relay .env or approved secret store. Do not upload real secrets to OneDrive."),
        ("Trusted proxy IP/CIDR", "server/.env as TRUSTED_PROXY_CIDRS"),
        ("Epiphan HTTPS/TLS settings", "server/.env as EPIPHAN_USE_HTTPS and EPIPHAN_VERIFY_TLS"),
        ("Room PC name, Epiphan IP, recorder ID, control mode, certificate identity", "Relay database using server/scripts/manage_rooms.py"),
        ("Client certificate paths", "Intune install command and client.toml"),
        ("Kuando light approach", "Intune install command and client.toml [indicator] section"),
        ("Pilot test results", "Handover notes and go/no-go decision"),
    ]
    add_table(doc, ["Answer type", "Where it goes"], rows, widths=[2.6, 3.9])


def typical_questions(doc: Document) -> None:
    add_heading(doc, "Typical Questions And Short Answers", 1)
    qa = [
        ("Can this run on Azure?", "Yes, if the Azure server has private network access to the Epiphan Pearls on the QUB AV network. If it cannot reach the Pearls, it cannot act as the relay."),
        ("Do we need one relay per classroom?", "No. One central relay can serve many classrooms. Each request includes the lectern PC name, and the relay routes it to the correct Pearl."),
        ("Can multiple rooms press F9 at the same time?", "Yes. The relay handles separate requests and sends each one to the correct mapped Pearl."),
        ("Why not let each PC talk directly to the Pearl?", "Because that would spread sensitive Epiphan addresses and credentials across classroom PCs. The relay keeps those details central."),
        ("What if the relay is down?", "The shortcut buttons will not work. The normal Panopto/Epiphan support process should remain the fallback."),
        ("What should be tested first?", "One pilot room. Prove F9 pause/resume, F10 stop, certificate rejection, room mapping, and Kuando light behaviour before wider rollout."),
    ]
    for question, answer in qa:
        add_heading(doc, question, 2)
        add_body(doc, answer)


def add_heading(doc: Document, text: str, level: int) -> None:
    p = doc.add_heading(text, level=level)
    if level == 1:
        add_bottom_border(p, QUB_GOLD)


def add_body(doc: Document, text: str) -> None:
    p = doc.add_paragraph(text)
    p.paragraph_format.space_after = Pt(6)


def add_bullet(doc: Document, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.add_run(text)
    p.paragraph_format.space_after = Pt(3)


def add_callout(doc: Document, title: str, body: str, fill: str) -> None:
    table = doc.add_table(rows=1, cols=1)
    table.autofit = False
    table.alignment = 0
    cell = table.cell(0, 0)
    set_cell_fill(cell, fill)
    set_cell_margins(cell, top=140, bottom=140, start=170, end=170)
    p = cell.paragraphs[0]
    run = p.add_run(title)
    run.bold = True
    run.font.color.rgb = rgb(QUB_BLUE)
    run.font.size = Pt(10.5)
    p.paragraph_format.space_after = Pt(3)
    p2 = cell.add_paragraph(body)
    p2.paragraph_format.space_after = Pt(0)
    set_table_width(table, [6.5])
    remove_table_borders(table)
    add_spacer(doc, 6)


def add_table(
    doc: Document,
    headers: list[str],
    rows: list[tuple[str, ...] | list[str]],
    *,
    widths: list[float],
    font_size: float = 9.0,
    response_rows: bool = False,
) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.autofit = False
    table.style = "Table Grid"
    set_table_width(table, widths)
    header_cells = table.rows[0].cells
    for idx, header in enumerate(headers):
        cell = header_cells[idx]
        set_cell_fill(cell, QUB_BLUE)
        set_cell_margins(cell, top=100, bottom=100, start=110, end=110)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(header)
        run.bold = True
        run.font.color.rgb = rgb(WHITE)
        run.font.size = Pt(font_size)
    for row in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            cell = cells[idx]
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell, top=110, bottom=110, start=110, end=110)
            if idx == 1 and response_rows:
                set_cell_fill(cell, PALE_GREY)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(str(value))
            run.font.size = Pt(font_size)
            run.font.color.rgb = rgb(INK)
    add_spacer(doc, 8)


def set_table_width(table, widths_in: list[float]) -> None:
    for row in table.rows:
        for idx, width in enumerate(widths_in):
            row.cells[idx].width = Inches(width)


def set_cell_fill(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top: int, bottom: int, start: int, end: int) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin_name, value in {"top": top, "bottom": bottom, "start": start, "end": end}.items():
        node = tc_mar.find(qn(f"w:{margin_name}"))
        if node is None:
            node = OxmlElement(f"w:{margin_name}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def remove_table_borders(table) -> None:
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = OxmlElement(f"w:{edge}")
        tag.set(qn("w:val"), "nil")
        borders.append(tag)


def add_colour_band(doc: Document, colour: str, height_twips: int) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(10)
    p_pr = p._p.get_or_add_pPr()
    border = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(max(24, height_twips // 12)))
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), colour)
    border.append(bottom)
    p_pr.append(border)


def add_bottom_border(paragraph, colour: str) -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    border = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "8")
    bottom.set(qn("w:space"), "3")
    bottom.set(qn("w:color"), colour)
    border.append(bottom)
    p_pr.append(border)


def add_spacer(doc: Document, points: float) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(points)


def rgb(hex_value: str) -> RGBColor:
    return RGBColor.from_string(hex_value)


if __name__ == "__main__":
    main()
