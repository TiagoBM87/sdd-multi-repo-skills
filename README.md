# SDD Multi-Repo Skills — pacote de distribuição

Distribui as skills `sdd`, `sdd-hub` e `sdd-spoke` para OpenCode, Claude Code, Cursor, Codex, GitHub Copilot, Devin, Windsurf e Kiro.

As skills seguem o padrão aberto [Agent Skills](https://agentskills.io). Não há registry global: cada repositório Hub/Spoke guarda seu próprio estado em `.specify/` e `specs/`.

## Instalar

Windows:

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1 -Agent all
```

macOS/Linux:

```bash
chmod +x install.sh
./install.sh --agent all
```

`-Agent all` instala em `~/.config/opencode/skills`, `~/.claude/skills` e `~/.agents/skills` (este último atende Cursor, Codex, Copilot, Devin e Kiro), além dos diretórios explícitos de Codex, Copilot, Devin e Kiro. Windsurf é instalado com `-Agent windsurf` / `--agent windsurf` por depender de um canal.

Outros exemplos:

```powershell
.\install.ps1 -Agent opencode,claude -Force
.\install.ps1 -Agent all -Scope project -ProjectRoot C:\repo\do\time
```

```bash
./install.sh --agent agents,codex --scope user --force
./install.sh --agent all --scope project --project-root /repo/do/time
```

Use `-Link`/`--link` para criar junctions/symlinks apontando para este clone — assim um `git pull` atualiza todas as ferramentas sem copiar.

## Invocação

| Ferramenta | Prefixo |
| :--- | :--- |
| OpenCode | `@sdd`, `@sdd-hub`, `@sdd-spoke` |
| Claude Code, Cursor, Copilot, Devin, Windsurf, Kiro | `/sdd`, `/sdd-hub`, `/sdd-spoke` |
| Codex | `$sdd`, `$sdd-hub`, `$sdd-spoke` (ou `/skills`) |

## Conteúdo

```
skills/
├── sdd/            # roteador + README + guia de instalacao e uso
├── sdd-hub/        # setup, specify, delegate, distribute, gate, status
│   ├── references/
│   ├── templates/
│   ├── scripts/
│   └── agents/openai.yaml
└── sdd-spoke/      # intake, run, gate, status
    ├── references/
    ├── templates/
    └── agents/openai.yaml
```

A documentação canônica está em `skills/sdd/INSTALACAO-E-USO.md` (§18 cobre a distribuição multiagente; §19 cobre diagramas draw.io opcionais; §20 cobre PRD opcional). Toda alteração nas skills deve atualizar esse guia no mesmo ajuste.

## Atualizar o pacote

Depois de editar as skills no OpenCode:

```powershell
.\sync-skills.ps1
```

Depois, faça commit/tag e rode o instalador nas outras máquinas/ferramentas.

## Versionamento

`VERSION` e `CHANGELOG.md` acompanham o pacote. Crie uma tag por release.
