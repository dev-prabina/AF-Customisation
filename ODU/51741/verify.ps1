<#
.SYNOPSIS
    Verifies live JODU51741 NetCraft Argon Light deployment integrity and HTTPS availability.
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
    [string]$PayloadDir = ''
)

$RootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$DeployScript = Join-Path $RootDir 'deploy.py'

$py = (Get-Command 'python','python3','py' -ErrorAction SilentlyContinue | Select-Object -First 1).Source
if (-not $py) {
    Write-Host "[FAIL] Python 3 not found on PATH." -ForegroundColor Red
    exit 1
}

$pyArgs = @($DeployScript, '--action', 'verify', '--transport', $Transport.ToLowerInvariant(), '--ssh-host', $SshHost, '--ssh-user', $SshUser, '--ssh-port', "$SshPort")
if ($SshKeyPath)       { $pyArgs += @('--ssh-key', $SshKeyPath) }
if ($AcceptNewHostKey) { $pyArgs += '--accept-new-host-key' }
if ($Serial)           { $pyArgs += @('--serial', $Serial) }
if ($AdbPath)          { $pyArgs += @('--adb-path', $AdbPath) }
if ($PayloadDir)       { $pyArgs += @('--payload-dir', $PayloadDir) }

& $py @pyArgs
exit $LASTEXITCODE
