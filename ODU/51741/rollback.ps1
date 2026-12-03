<#
.SYNOPSIS
    Restores the stock Jio ODU Web UI styling and removes NetCraft Argon v3.2.0 assets.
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
    [string]$BackupDir = ''
)

$RootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$InstallScript = Join-Path $RootDir 'install.ps1'

$forward = @{
    Transport = $Transport
    SshHost   = $SshHost
    SshUser   = $SshUser
    SshPort   = $SshPort
    Rollback  = $true
}
if ($SshKeyPath)       { $forward.SshKeyPath = $SshKeyPath }
if ($AcceptNewHostKey) { $forward.AcceptNewHostKey = $true }
if ($Serial)           { $forward.Serial = $Serial }
if ($AdbPath)          { $forward.AdbPath = $AdbPath }
if ($BackupDir)        { $forward.BackupDir = $BackupDir }

& $InstallScript @forward
exit $LASTEXITCODE
