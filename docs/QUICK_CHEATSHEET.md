# QUB Epiphan F9/F10 Shortcut Relay - Quick Cheat Sheet

## The One-Sentence Plan

Put a small app on each lectern PC so F9/F10 feels normal for lecturers, but keep the sensitive Epiphan room addresses and passwords on a secure central relay instead of on the classroom computer.

## What Happens When A Lecturer Presses F9 Or F10

1. The lecturer presses F9 or F10 on the lectern PC.
2. The Windows tray app sends a secure request to the relay.
3. The relay checks: "Is this really the expected PC for this room?"
4. The relay looks up the correct Epiphan recorder for that PC.
5. The relay tells the Epiphan to pause, resume, start, or stop the Panopto/CMS event.
6. The lecturer sees a desktop notification and the Kuando light changes colour.

## The Steps To Drive The Project

1. Choose one pilot room that is low risk but realistic.
2. Ask QUB technical teams for the room details listed below.
3. Build or allocate the central relay server.
4. Create the secure relay address, for example `epiphan-relay.qub.ac.uk`.
5. Set up certificates so only trusted lectern PCs can call the relay.
6. Add the pilot room mapping to the relay database.
7. Build the Windows client EXE.
8. Package the client in Microsoft Intune.
9. Deploy to the pilot lectern PC.
10. Confirm `/readyz` returns ok and `GET /trigger` is rejected.
11. Run a live test with a Panopto/CMS test recording.
12. Fix any pilot findings, then roll out room by room or building by building.

## Details You Need From QUB Technical Colleagues

| What you need | Plain-English meaning | Who can usually provide it |
| --- | --- | --- |
| Relay DNS name | The friendly web address the classroom PC calls, such as `epiphan-relay.qub.ac.uk`. | Network/DNS team |
| Relay server or VM | The central computer/container host that runs the relay. | Infrastructure/server team |
| Firewall rules | Permission for lectern PCs to reach the relay, and for the relay to reach Epiphan devices. | Network/security team |
| Server TLS certificate | The certificate that proves the relay address is genuine. | PKI/certificate or infrastructure team |
| Client certificate CA | The authority that proves a lectern PC is a trusted QUB device. | PKI/certificate or endpoint team |
| Trusted proxy source | The Nginx proxy IP or CIDR that FastAPI should trust for forwarded mTLS headers. | Infrastructure/network team |
| Lectern PC computer name | The Windows name of the classroom PC, for example `QUB-LEC-LANY101`. | Endpoint/Intune or classroom IT team |
| Epiphan IP address | The network address of the Epiphan recorder in that room. | AV/Epiphan/Panopto support |
| Recorder ID | The internal recorder/channel number on the Epiphan. | AV/Epiphan support |
| Epiphan Operator account | A limited account the relay uses to control recordings. | Epiphan administrator |
| Control mode | Whether to use Panopto/CMS event control first, legacy recorder control, or CMS only. | AV/Panopto and Epiphan support |
| Kuando light approach | Whether this app controls the light directly, talks to a local bridge, or leaves it disabled. | AV/Panopto support and endpoint team |

## Terms And Addresses In Plain English

`Relay`: The safe middleman. It receives the F9/F10 request and talks to the correct Epiphan.

`Relay URL`: The web address of the relay, for example `https://epiphan-relay.qub.ac.uk`.

`DNS name`: A readable name for a server. It avoids hard-coding a raw IP address into every PC.

`TLS certificate`: The padlock proof that a server is the one it claims to be.

`mTLS`: Mutual TLS. Both sides prove who they are: the relay proves itself to the PC, and the PC proves itself to the relay.

`Client certificate`: The proof installed on the lectern PC so the relay can trust it.

`Certificate subject`: A name inside the certificate, often containing the Windows computer name.

`Certificate serial`: A unique certificate number. This is stronger than relying only on the subject name.

`Epiphan IP address`: The network address of the physical Epiphan Pearl device in a room.

`Recorder ID`: The specific recording channel inside the Epiphan device.

`CMS event`: The scheduled Panopto-style recording event controlled through the Epiphan API.

`Legacy control`: Older Epiphan recorder commands. Useful as a fallback, but CMS event control is preferred where it works.

`Intune`: Microsoft's endpoint deployment tool. It installs the client app on the lectern PCs.

`Kuando light`: The room status light. In this design, red means recording, yellow/orange means paused, grey means stopped/ready, and blue means error.

## Suggested QUB People Or Teams To Bring In

| Role/team | What you need from them |
| --- | --- |
| AV/Panopto service owner | Confirm the teaching-room workflow, pilot room, test session, and sign-off criteria. |
| Epiphan administrator or AV engineer | Provide Epiphan IPs, recorder IDs, firmware/API confirmation, and the Operator account. |
| Endpoint/Intune administrator | Package and deploy the Windows client, confirm startup behaviour, and handle client certificates/config. |
| Network/DNS administrator | Create the relay DNS name and firewall routes between lectern PCs, the relay, and Epiphan devices. |
| PKI/certificate administrator | Provide the server certificate and the trusted client certificate chain for lectern PCs. |
| Infrastructure/Linux administrator | Host the Docker/Nginx/FastAPI relay and set up service restart, backups, and monitoring. |
| Information security | Review mTLS, credential storage, firewall exposure, logging, and support access. |
| Service desk or classroom support | Own first-line checks: tray icon, certificate present, room mapping enabled, light status, and escalation path. |
| Change/release manager | Schedule pilot and phased rollout so live teaching is protected. |

## Pilot Success Checklist

- The lecturer can use F9/F10 without opening Epiphan or Panopto admin screens.
- No Epiphan IP address, recorder ID, username, or password is stored on the lectern PC.
- The relay rejects an unmapped PC.
- The relay rejects a PC with the wrong certificate.
- The relay rejects spoofed mTLS headers from outside the trusted proxy source.
- The relay rejects `GET /trigger`; shortcut actions use `POST /trigger`.
- F9 pauses and resumes a test event.
- F10 stops a running or paused test event.
- The Kuando light colours match the agreed states.
- The support team knows how to disable a room quickly.
