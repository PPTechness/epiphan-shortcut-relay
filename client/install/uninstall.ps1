$ErrorActionPreference = "Stop"

$RunKey = "HKLM:\Software\Microsoft\Windows\CurrentVersion\Run"
$ValueName = "QUB Epiphan Shortcuts"
$InstallDir = "C:\Program Files\QUB\EpiphanShortcuts"
$ConfigDir = "C:\ProgramData\QUB\EpiphanShortcuts"

if (Get-ItemProperty -Path $RunKey -Name $ValueName -ErrorAction SilentlyContinue) {
    Remove-ItemProperty -Path $RunKey -Name $ValueName -Force
}

Remove-Item -Path $InstallDir -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item -Path $ConfigDir -Recurse -Force -ErrorAction SilentlyContinue

Write-Host "Uninstalled QUB Epiphan Shortcuts."
