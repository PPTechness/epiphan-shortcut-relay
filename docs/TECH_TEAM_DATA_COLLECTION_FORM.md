# QUB Epiphan Relay - Technical Data Collection Form

## Plain-English Purpose

This form collects the practical details needed to turn the Epiphan F9/F10 shortcut project from a working project pack into a live pilot.

The idea is simple:

1. A lecturer presses F9 or F10 on the lectern PC.
2. The PC sends a small request to the central relay.
3. The relay checks that the PC is trusted.
4. The relay looks up which Epiphan Pearl belongs to that room.
5. The relay sends the correct command to the Pearl/Panopto event.

Please fill in only the sections relevant to your team. If something is unknown, write "unknown" rather than leaving it blank.

## Who Completed This Form

| Field | Answer |
| --- | --- |
| Team or service area |  |
| Main contact |  |
| Email or Teams contact |  |
| Date completed |  |
| Is this for pilot, wider rollout, or both? |  |

## 1. Relay Hosting

This section is for Infrastructure, Cloud, or Server teams.

| Question | Answer |
| --- | --- |
| Where should the relay run? Internal VM, Azure VM, container host, or other? |  |
| If Azure is proposed, will it have private network access back to the AV/Epiphan network? |  |
| Proposed server or VM name |  |
| Operating system or platform |  |
| Who will patch and maintain it? |  |
| Who will monitor it? |  |
| Backup approach for the relay database and config |  |
| Any restrictions on Docker or containers? |  |

## 2. Relay Address And DNS

This section is for Network/DNS or Infrastructure teams.

| Question | Answer |
| --- | --- |
| Final relay DNS name, for example `epiphan-relay.qub.ac.uk` |  |
| Is the DNS name internal only or externally visible? |  |
| Who owns DNS changes for this address? |  |
| Expected IP address or load balancer address |  |
| Is a load balancer or reverse proxy required in front of Nginx? |  |

## 3. Network And Firewall Rules

This section is for Network/Security teams.

| Required route | Answer |
| --- | --- |
| Lectern PCs to relay on TCP 443 allowed? |  |
| Relay to Epiphan Pearl devices allowed? |  |
| Which ports are allowed from relay to Pearl devices? HTTP 80, HTTPS 443, or both? |  |
| Should lectern PCs be blocked from talking directly to the Pearls for this shortcut system? |  |
| If Azure is used, what private route/VPN/ExpressRoute will connect Azure to the AV network? |  |
| Any network zones or firewall names involved? |  |
| Confirmed trusted proxy source IP/CIDR for `TRUSTED_PROXY_CIDRS` |  |

## 4. Certificates And Device Identity

This section is for PKI, Endpoint, Infrastructure, and Security teams.

| Question | Answer |
| --- | --- |
| Who provides the server TLS certificate for the relay DNS name? |  |
| Server certificate source or process |  |
| Who provides the client/device certificates for lectern PCs? |  |
| Client certificate CA file to trust at Nginx |  |
| Will the Windows client use certificate files, Windows certificate store, or another managed method? |  |
| If files are used, where will Intune place the client certificate and key? |  |
| Preferred room identity check: certificate subject, certificate serial, or both? |  |
| Any certificate renewal process to document? |  |

## 5. Epiphan Pearl And Panopto/CMS Details

This section is for AV, Epiphan, or Panopto support teams.

| Question | Answer |
| --- | --- |
| Epiphan model or models in scope, for example Pearl Mini, Pearl 2, Pearl Nano |  |
| Firmware version or approved firmware range |  |
| Is the Pearl REST API enabled and reachable from the relay? |  |
| Should the relay use HTTPS to the Pearls? |  |
| Should the relay verify Pearl TLS certificates? |  |
| Who will create the Epiphan Operator account? |  |
| Where will the Operator password be stored? Relay `.env` or approved secret store? |  |
| Is `cms_first` the right default control mode for pilot rooms? |  |
| Are any rooms expected to need `legacy` mode? |  |
| Any known Panopto/CMS event behaviour to watch for? |  |

## 6. Room Mapping Table

This is the most important rollout table. Add one row per pilot room first. More rows can be added later for wider rollout.

| Room | Lectern PC name | Epiphan IP/address | Recorder ID | Control mode | Expected certificate subject or serial | Enabled for pilot? | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  | cms_first |  | Yes / No |  |
|  |  |  |  | cms_first |  | Yes / No |  |
|  |  |  |  | cms_first |  | Yes / No |  |

## 7. Windows Client And Intune Deployment

This section is for Endpoint/Intune teams.

| Question | Answer |
| --- | --- |
| Who will build the Windows client EXE? |  |
| Who will create the Intune Win32 app package? |  |
| Test device group for pilot deployment |  |
| Production device group or staged rollout plan |  |
| Confirmed install path | `C:\Program Files\QUB\EpiphanShortcuts` |
| Confirmed config path | `C:\ProgramData\QUB\EpiphanShortcuts\client.toml` |
| Confirmed startup method | HKLM Run entry for interactive user session |
| Detection rule to use in Intune | File exists: `QUB-Epiphan-Shortcuts.exe` |
| Any endpoint restrictions on global hotkeys, tray apps, or PyInstaller apps? |  |

## 8. Kuando Light Approach

This section is for AV/Panopto and Endpoint teams.

| Question | Answer |
| --- | --- |
| Are Kuando lights present in the pilot rooms? |  |
| Does an existing Panopto light service already control the USB light? |  |
| Preferred approach: direct, command bridge, HTTP bridge, or disabled |  |
| If command bridge, what command should the client call? |  |
| If HTTP bridge, what local URL should the client call? |  |
| Confirmed colour meaning: red recording, yellow/orange paused, grey stopped, blue error | Yes / No |

## 9. Pilot Test Plan

This section is for AV/Panopto, Endpoint, Infrastructure, and Service Desk.

| Test | Owner | Pass result | Result |
| --- | --- | --- | --- |
| Relay health check |  | `/healthz` returns ok |  |
| Relay readiness check |  | `/readyz` returns ok |  |
| Request without certificate is rejected |  | Relay/Nginx rejects it |  |
| Spoofed mTLS headers outside trusted proxy source are rejected |  | Relay rejects request |  |
| `GET /trigger` is rejected |  | Relay returns method not allowed |  |
| Wrong PC or wrong certificate is rejected |  | Relay returns not authorised |  |
| F9 pauses a running event |  | Recording pauses |  |
| F9 resumes a paused event |  | Recording resumes |  |
| F10 stops a running or paused event |  | Recording stops |  |
| Kuando light shows agreed colours |  | Colours match support guidance |  |
| Support team can disable a room mapping |  | Disabled room is blocked |  |

## 10. Service Desk And Support

| Question | Answer |
| --- | --- |
| First-line support owner |  |
| Escalation route if F9/F10 fails |  |
| Who can disable a room quickly? |  |
| Who can update room mappings? |  |
| Who can restart the relay? |  |
| Who can rotate the Epiphan Operator password? |  |
| Where should support logs or correlation IDs be checked? |  |

## How These Answers Update The Project

The answers above are used as follows:

| Answer type | Where it goes |
| --- | --- |
| Relay DNS name | Client install command and `client.toml` |
| Epiphan Operator username/password | Relay `.env` or approved secret store. Do not upload real secrets to OneDrive. |
| Trusted proxy IP/CIDR | `server/.env` as `TRUSTED_PROXY_CIDRS` |
| Epiphan HTTPS/TLS settings | `server/.env` as `EPIPHAN_USE_HTTPS` and `EPIPHAN_VERIFY_TLS` |
| Room PC name, Epiphan IP, recorder ID, control mode, certificate identity | Relay database using `server/scripts/manage_rooms.py` |
| Client certificate paths | Intune install command and `client.toml` |
| Kuando light approach | Intune install command and `client.toml` `[indicator]` section |
| Pilot test results | Handover notes and go/no-go decision |

## Typical Questions And Short Answers

**Can this run on Azure?**

Yes, if the Azure server has private network access to the Epiphan Pearls on the QUB AV network. If it cannot reach the Pearls, it cannot act as the relay.

**Do we need one relay per classroom?**

No. One central relay can serve many classrooms. Each request includes the lectern PC name, and the relay routes it to the correct Pearl.

**Can multiple rooms press F9 at the same time?**

Yes. The relay handles separate requests and sends each one to the correct mapped Pearl.

**Why not let each PC talk directly to the Pearl?**

Because that would spread sensitive Epiphan addresses and credentials across classroom PCs. The relay keeps those details central.

**What if the relay is down?**

The shortcut buttons will not work. The normal Panopto/Epiphan support process should remain the fallback.

**What should be tested first?**

One pilot room. Prove F9 pause/resume, F10 stop, certificate rejection, room mapping, and Kuando light behaviour before wider rollout.
