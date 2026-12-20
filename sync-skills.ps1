<#
.SYNOPSIS
Atualiza o diretório skills/ deste pacote a partir das skills instaladas no OpenCode.
#>
[CmdletBinding()]
param(
    [string]$OpenCodeSkills = "$env:USERPROFILE\.config\opencode\skills",
    [string]$TargetDir = ''
)

$ErrorActionPreference = 'Stop'
if (-not $TargetDir) {
    $scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
    $TargetDir = Join-Path $scriptDir 'skills'
}
foreach ($name in @('sdd', 'sdd-hub', 'sdd-spoke')) {
    $src = Join-Path $OpenCodeSkills $name
    if (-not (Test-Path (Join-Path $src 'SKILL.md'))) {
        throw "Skill '$name' não encontrada em $src"
    }
    $dest = Join-Path $TargetDir $name
    if (Test-Path $dest) { Remove-Item -Recurse -Force $dest }
    Copy-Item -Recurse -Force $src $dest
    Write-Host "sincronizado: $name"
}
Write-Host "Pacote atualizado em $TargetDir."
