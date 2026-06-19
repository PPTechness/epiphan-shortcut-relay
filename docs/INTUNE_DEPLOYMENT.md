# Microsoft Intune Deployment Guide

This guide packages the Windows client as a Win32 app and configures it to start for each interactive user. Use a test device group before assigning to classroom PCs.

## 1. Build the Client

On a clean Windows packaging machine:

```powershell
cd client
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python build_exe.py
```

The executable is created at:

```text
client\dist\QUB-Epiphan-Shortcuts.exe
```

## 2. Prepare the Intune Source Folder

Create a folder such as `C:\IntuneSource\EpiphanShortcuts` containing:

```text
QUB-Epiphan-Shortcuts.exe
install.ps1
uninstall.ps1
register_startup.ps1
```

If client certificates are deployed as files, include them only if this matches QUB device-certificate policy. The preferred approach is for Intune or certificate enrolment policy to place certificates before the app installs.

## 3. Create the `.intunewin` Package

Download the Microsoft Win32 Content Prep Tool, then run:

```powershell
.\IntuneWinAppUtil.exe `
  -c C:\IntuneSource\EpiphanShortcuts `
  -s install.ps1 `
  -o C:\IntuneOutput\EpiphanShortcuts
```

Upload the generated `.intunewin` file in Intune as a Windows app (Win32).

## 4. Install Command

Example install command:

```powershell
powershell.exe -ExecutionPolicy Bypass -File .\install.ps1 -RelayUrl "https://epiphan-relay.qub.ac.uk" -ClientCertPath "C:\ProgramData\QUB\EpiphanShortcuts\certs\client.pem" -ClientKeyPath "C:\ProgramData\QUB\EpiphanShortcuts\certs\client.key"
```

If the deployment uses a certificate store or proxy-level machine certificate instead of file-based certificates, omit `-ClientCertPath` and `-ClientKeyPath` and update the client configuration method accordingly.

The installer enables the Kuando indicator layer by default. The light mapping is red for recording, yellow/orange for pause, grey for stopped/ready, and blue for errors. Use `-IndicatorEnabled $false` for PCs without a light.
The generated `client.toml` is written as UTF-8 without a byte-order mark so Python's TOML parser can read it reliably on managed Windows devices.

If the existing Panopto light service must remain the direct USB owner, use a bridge instead of direct `busylight_core` control:

```powershell
powershell.exe -ExecutionPolicy Bypass -File .\install.ps1 `
  -RelayUrl "https://epiphan-relay.qub.ac.uk" `
  -IndicatorDriver "http" `
  -IndicatorHttpUrl "http://127.0.0.1:8989/light/state"
```

Or for a local command bridge:

```powershell
powershell.exe -ExecutionPolicy Bypass -File .\install.ps1 `
  -RelayUrl "https://epiphan-relay.qub.ac.uk" `
  -IndicatorDriver "command" `
  -IndicatorCommand "C:\Program Files\QUB\LightBridge\lightbridge.exe" "--state" "{state}" "--colour" "{colour}"
```

The installer fails if the EXE is missing, if the relay URL is not HTTPS outside localhost, or if only one of `-ClientCertPath` and `-ClientKeyPath` is supplied. If QUB uses certificate-store or proxy-supplied device identity instead of PEM files, leave both certificate path values blank and confirm the endpoint certificate approach with the PKI/endpoint team.

## 5. Uninstall Command

```powershell
powershell.exe -ExecutionPolicy Bypass -File .\uninstall.ps1
```

## 6. Detection Rule

Use a file detection rule:

```text
Path: C:\Program Files\QUB\EpiphanShortcuts
File: QUB-Epiphan-Shortcuts.exe
Detection method: File exists
```

## 7. Startup Behaviour

The installer writes an HKLM Run entry:

```text
HKLM\Software\Microsoft\Windows\CurrentVersion\Run\QUB Epiphan Shortcuts
```

This starts the tray app when a user signs in. Do not install it as a Windows service because global hotkeys and tray notifications must run in the interactive user session.

## 8. Rollout Checks

- Confirm the client appears in the tray after sign-in.
- Confirm the relay URL in `C:\ProgramData\QUB\EpiphanShortcuts\client.toml`.
- Confirm the device certificate is present and valid.
- Confirm `client.toml` contains no Epiphan IPs, recorder IDs, usernames, or passwords.
- Test F9/F10 in one classroom mapped to a non-critical Epiphan device before wider rollout.
- Check the returned correlation ID in relay logs if a toast notification reports a failure.
