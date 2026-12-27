# Installs the unity-gamedev-team into a Unity project, or updates it there: runs install.sh with Git's bash.
# Usage (from this repo):  .\install.ps1 -Project "D:\Projects\MyGame" [-Force]

param(
    [Parameter(Mandatory = $true)][string]$Project,
    [switch]$Force
)

$ErrorActionPreference = "Stop"
# git.exe is in Git\cmd, or in Git\mingw64\bin when started from Git Bash
$folder = Split-Path (Get-Command git).Source
while ($folder -and -not (Test-Path "$folder\bin\bash.exe")) { $folder = Split-Path $folder }
if (-not $folder) { throw "Git Bash not found. Run install.sh in any bash instead." }
$bash = "$folder\bin\bash.exe"

$arguments = @((Join-Path $PSScriptRoot "install.sh"), $Project)
if ($Force) { $arguments += "--force" }
& $bash $arguments
exit $LASTEXITCODE
