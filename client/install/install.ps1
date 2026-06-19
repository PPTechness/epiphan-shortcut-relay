param(
    [string]$SourceExe = ".\QUB-Epiphan-Shortcuts.exe",
    [Parameter(Mandatory = $true)]
    [string]$RelayUrl,
    [string]$ClientCertPath = "",
    [string]$ClientKeyPath = "",
    [bool]$VerifyTls = $true,
    [bool]$IndicatorEnabled = $true,
    [string]$IndicatorDriver = "busylight_core",
    [string]$IndicatorHttpUrl = "",
    [string[]]$IndicatorCommand = @()
)

$ErrorActionPreference = "Stop"

function ConvertTo-TomlString {
    param([string]$Value)
    return '"' + $Value.Replace('\', '\\').Replace('"', '\"') + '"'
}

function ConvertTo-TomlArray {
    param([string[]]$Values)
    if (-not $Values -or $Values.Count -eq 0) {
        return $null
    }
    $items = $Values | ForEach-Object { ConvertTo-TomlString $_ }
    return "[" + ($items -join ", ") + "]"
}

if (-not (Test-Path -LiteralPath $SourceExe -PathType Leaf)) {
    throw "Source executable was not found: $SourceExe"
}

try {
    $RelayUri = [System.Uri]::new($RelayUrl)
} catch {
    throw "RelayUrl must be an absolute HTTP or HTTPS URL."
}
if (-not $RelayUri.IsAbsoluteUri -or -not $RelayUri.Host) {
    throw "RelayUrl must be an absolute HTTP or HTTPS URL."
}
$localRelayHosts = @("localhost", "127.0.0.1", "::1")
if ($RelayUri.Scheme -ne "https" -and $localRelayHosts -notcontains $RelayUri.Host) {
    throw "RelayUrl must use HTTPS unless it points to localhost for development."
}

if ([bool]$ClientCertPath -xor [bool]$ClientKeyPath) {
    throw "ClientCertPath and ClientKeyPath must be supplied together, or both left blank."
}

$validIndicatorDrivers = @("auto", "busylight_core", "command", "http")
$IndicatorDriver = $IndicatorDriver.ToLowerInvariant()
if ($validIndicatorDrivers -notcontains $IndicatorDriver) {
    throw "IndicatorDriver must be one of: $($validIndicatorDrivers -join ', ')."
}
if ($IndicatorDriver -eq "http" -and [string]::IsNullOrWhiteSpace($IndicatorHttpUrl)) {
    throw "IndicatorHttpUrl is required when IndicatorDriver is http."
}
if ($IndicatorDriver -eq "command" -and (-not $IndicatorCommand -or $IndicatorCommand.Count -eq 0)) {
    throw "IndicatorCommand is required when IndicatorDriver is command."
}

$InstallDir = "C:\Program Files\QUB\EpiphanShortcuts"
$ConfigDir = "C:\ProgramData\QUB\EpiphanShortcuts"
$ExeName = "QUB-Epiphan-Shortcuts.exe"
$ConfigPath = Join-Path $ConfigDir "client.toml"

New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null
New-Item -ItemType Directory -Force -Path $ConfigDir | Out-Null

Copy-Item -Path $SourceExe -Destination (Join-Path $InstallDir $ExeName) -Force

$verifyText = if ($VerifyTls) { "true" } else { "false" }
$indicatorText = if ($IndicatorEnabled) { "true" } else { "false" }
$indicatorExtra = ""
if ($IndicatorHttpUrl) {
    $indicatorExtra += "`nhttp_url = $(ConvertTo-TomlString $IndicatorHttpUrl)"
}
$indicatorCommandToml = ConvertTo-TomlArray $IndicatorCommand
if ($indicatorCommandToml) {
    $indicatorExtra += "`ncommand = $indicatorCommandToml"
}

$ConfigText = @"
relay_url = $(ConvertTo-TomlString $RelayUrl)
request_timeout_seconds = 5
verify_tls = $verifyText
client_cert_path = $(ConvertTo-TomlString $ClientCertPath)
client_key_path = $(ConvertTo-TomlString $ClientKeyPath)
hotkey_debounce_ms = 750

[indicator]
enabled = $indicatorText
driver = $(ConvertTo-TomlString $IndicatorDriver)
blink_on_change = true$indicatorExtra
"@

$Utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($ConfigPath, $ConfigText, $Utf8NoBom)

& "$PSScriptRoot\register_startup.ps1" -ExecutablePath (Join-Path $InstallDir $ExeName)

Write-Host "Installed QUB Epiphan Shortcuts."
