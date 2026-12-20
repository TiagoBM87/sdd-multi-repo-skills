<#
.SYNOPSIS
Instala as skills SDD Multi-Repo para uma ou mais ferramentas de IA.

.EXAMPLE
.\install.ps1 -Agent all
Instala em OpenCode, Claude Code e no diretório padrão ~/.agents/skills (Cursor, Codex, Copilot, Devin, Kiro).

.EXAMPLE
.\install.ps1 -Agent opencode,claude -Force
Atualiza as skills no OpenCode e no Claude Code, substituindo os diretórios das três skills.

.EXAMPLE
.\install.ps1 -Agent all -Scope project -ProjectRoot C:\repo\do\time
Instala versões versionáveis no repositório do time.
#>
[CmdletBinding()]
param(
    [ValidateSet('opencode', 'claude', 'agents', 'codex', 'copilot', 'devin', 'windsurf', 'kiro', 'all')]
    [string[]]$Agent = @('opencode'),

    [ValidateSet('user', 'project')]
    [string]$Scope = 'user',

    [string]$HomeDir = $env:USERPROFILE,
    [string]$AppDataDir = '',
    [string]$ProjectRoot = (Get-Location).Path,
    [string]$SourceDir = '',
    [ValidateSet('windsurf', 'windsurf-next', 'windsurf-insiders')]
    [string]$WindsurfChannel = 'windsurf',

    [switch]$Force,
    [switch]$Link
)

$ErrorActionPreference = 'Stop'
if (-not $SourceDir) {
    $scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
    $SourceDir = Join-Path $scriptDir 'skills'
}
$skillNames = @('sdd', 'sdd-hub', 'sdd-spoke')
$prefixes = @{
    opencode = '@'; claude = '/'; agents = '/'; codex = '$';
    copilot = '/'; devin = '/'; windsurf = '/'; kiro = '/'
}

if ($Agent -contains 'all') {
    $selected = @('opencode', 'claude', 'agents', 'codex', 'copilot', 'devin', 'kiro')
} else {
    $selected = @($Agent | Select-Object -Unique)
}

foreach ($name in $skillNames) {
    if (-not (Test-Path (Join-Path $SourceDir "$name\SKILL.md"))) {
        throw "Skill '$name' ausente em $SourceDir. Rode sync-skills.ps1 ou clone o repositório completo."
    }
}

function Get-Target([string]$agentName) {
    if ($Scope -eq 'project') {
        switch ($agentName) {
            'opencode' { return $null } # OpenCode não tem diretório de projeto para skills
            'claude'   { return Join-Path $ProjectRoot '.claude\skills' }
            'agents'   { return Join-Path $ProjectRoot '.agents\skills' }
            'codex'    { return Join-Path $ProjectRoot '.codex\skills' }
            'copilot'  { return Join-Path $ProjectRoot '.github\skills' }
            'devin'    { return Join-Path $ProjectRoot '.devin\skills' }
            'windsurf' { return Join-Path $ProjectRoot '.windsurf\skills' }
            'kiro'     { return Join-Path $ProjectRoot '.kiro\skills' }
        }
    }
    switch ($agentName) {
        'opencode' { return Join-Path $HomeDir '.config\opencode\skills' }
        'claude'   { return Join-Path $HomeDir '.claude\skills' }
        'agents'   { return Join-Path $HomeDir '.agents\skills' }
        'codex'    { return Join-Path $HomeDir '.codex\skills' }
        'copilot'  { return Join-Path $HomeDir '.copilot\skills' }
        'devin'    {
            if ($IsWindows -or $env:OS -eq 'Windows_NT') {
                $appdata = if ($AppDataDir) { $AppDataDir } else { Join-Path $HomeDir 'AppData\Roaming' }
                return Join-Path $appdata 'devin\skills'
            }
            return Join-Path $HomeDir '.config\devin\skills'
        }
        'windsurf' { return Join-Path $HomeDir ".codeium\$WindsurfChannel\skills" }
        'kiro'     { return Join-Path $HomeDir '.kiro\skills' }
    }
    return $null
}

$installed = @()
foreach ($agentName in $selected) {
    $target = Get-Target $agentName
    if (-not $target) {
        Write-Warning "$agentName não suporta escopo de projeto; ignorado."
        continue
    }

    New-Item -ItemType Directory -Force $target | Out-Null
    Write-Host "[$agentName] -> $target"

    foreach ($name in $skillNames) {
        $dest = Join-Path $target $name
        $src = Join-Path $SourceDir $name

        if (Test-Path $dest) {
            if ($Link) {
                if (-not $Force) {
                    Write-Warning "$dest já existe; use -Force com -Link para substituir por junction."
                    continue
                }
                Remove-Item -Recurse -Force $dest
                New-Item -ItemType Junction -Path $dest -Target $src | Out-Null
            } elseif ($Force) {
                Remove-Item -Recurse -Force $dest
                Copy-Item -Recurse -Force $src $dest
            } else {
                Copy-Item -Recurse -Force $src $dest
            }
        } else {
            if ($Link) {
                New-Item -ItemType Junction -Path $dest -Target $src | Out-Null
            } else {
                Copy-Item -Recurse -Force $src $dest
            }
        }

        if (-not (Test-Path (Join-Path $dest 'SKILL.md'))) {
            throw "Falha na validação: $dest\SKILL.md não existe."
        }
    }
    $installed += $agentName
}

Write-Host ''
Write-Host 'Instalação concluída.'
Write-Host 'Prefixos de invocação:'
foreach ($agentName in ($installed | Select-Object -Unique)) {
    Write-Host ("  {0,-9} {1}sdd  |  {1}sdd-hub  |  {1}sdd-spoke" -f $agentName, $prefixes[$agentName])
}
Write-Host ''
Write-Host 'Próximo passo: abra a ferramenta e invoque o roteador (ex.: /sdd). No Hub, rode sdd-hub setup.'
