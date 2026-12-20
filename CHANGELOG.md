# Changelog

Formato: [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/). Versões: [Semantic Versioning](https://semver.org/lang/pt-BR/).

## [1.0.0] - 2026-12-18

### Adicionado

- Pacote distributável com `install.ps1` e `install.sh` para OpenCode, Claude Code, Cursor, Codex, GitHub Copilot, Devin, Windsurf e Kiro.
- `sync-skills.ps1` para atualizar o pacote a partir das skills instaladas no OpenCode.
- `agents/openai.yaml` em `sdd-hub` e `sdd-spoke` para manter invocação explícita no Codex.
- Frontmatter compatível com o padrão Agent Skills: `name` normalizado, `disable-model-invocation`, `triggers: [user]` e `metadata.opencode/autoinvoke`.
- Marcador `<skills-root>` nos playbooks, substituindo o caminho fixo do OpenCode.

### Alterado

- `sdd/INSTALACAO-E-USO.md` §18 reescrita para múltiplas ferramentas; §4 e §17 atualizados.

### Removido

- Nada. Nenhum registry global foi reintroduzido.
