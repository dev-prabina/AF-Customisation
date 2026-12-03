<#
.SYNOPSIS
    NetCraft Argon v3.2.0 Light Interface Installer Entry Point for JODU51741.

.DESCRIPTION
    PowerShell wrapper that invokes deploy.py for SSH (default) or ADB deployment,
    pre-flight device validation, UBIFS capacity checking, local backup, verification,
    and rollback. Prompts interactively for SSH credentials when required (zero
    hardcoded passwords).

.EXAMPLE
    .\install.ps1 -Transport SSH -SshHost 192.168.225.1

.EXAMPLE
    .\install.ps1 -Transport ADB -Serial 3044508c
#>
[CmdletBinding()]
param(
    [ValidateSet('SSH', 'ADB', 'Auto')]
    [string]$Transport = 'SSH',

    [string]$SshHost = '192.168.225.1',

    [string]$SshUser = 'root',

    [int]$SshPort = 22,

    [string]$SshKeyPath = '',

    [switch]$AcceptNewHostKey,

    [string]$Serial = '',

    [string]$AdbPath = '',

    [string]$PayloadDir = '',

    [string]$BackupDir = '',

    [int]$MinFreeKb = 1024,

    [switch]$SkipVerify,

    [switch]$DryRun,

    [switch]$Rollback
)

$ErrorActionPreference = 'Stop'
$RootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$DeployScript = Join-Path $RootDir 'deploy.py'

if (-not (Test-Path -LiteralPath $DeployScript)) {
    Write-Host "[FAIL] deploy.py not found next to install.ps1 ($DeployScript)." -ForegroundColor Red
    exit 1
}

function Resolve-Python {
    foreach ($candidate in @('python', 'python3', 'py')) {
        $cmd = Get-Command $candidate -ErrorAction SilentlyContinue
        if ($cmd) { return $cmd.Source }
    }
    throw "Python 3 not found on PATH. Install Python 3.9+ and run: pip install -r requirements.txt"
}

$py = Resolve-Python
$action = if ($Rollback) { 'rollback' } else { 'install' }
$pyArgs = @($DeployScript, '--action', $action, '--transport', $Transport.ToLowerInvariant(), '--ssh-host', $SshHost, '--ssh-user', $SshUser, '--ssh-port', "$SshPort", '--min-free-kb', "$MinFreeKb")

if ($SshKeyPath)       { $pyArgs += @('--ssh-key', $SshKeyPath) }
if ($AcceptNewHostKey) { $pyArgs += '--accept-new-host-key' }
if ($Serial)           { $pyArgs += @('--serial', $Serial) }
if ($AdbPath)          { $pyArgs += @('--adb-path', $AdbPath) }
if ($PayloadDir)       { $pyArgs += @('--payload-dir', $PayloadDir) }
if ($BackupDir)        { $pyArgs += @('--backup-dir', $BackupDir) }
if ($SkipVerify)       { $pyArgs += '--skip-verify' }
if ($DryRun)           { $pyArgs += '--dry-run' }

& $py @pyArgs
exit $LASTEXITCODE
