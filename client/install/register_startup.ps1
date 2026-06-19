param(
    [Parameter(Mandatory = $true)]
    [string]$ExecutablePath
)

$ErrorActionPreference = "Stop"

$RunKey = "HKLM:\Software\Microsoft\Windows\CurrentVersion\Run"
$ValueName = "QUB Epiphan Shortcuts"
$ValueData = "`"$ExecutablePath`""

New-Item -Path $RunKey -Force | Out-Null
Set-ItemProperty -Path $RunKey -Name $ValueName -Value $ValueData

Write-Host "Registered startup entry for all users."
