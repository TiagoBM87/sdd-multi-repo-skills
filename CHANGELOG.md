# Changelog

Formato: [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/). Versões: [Semantic Versioning](https://semver.org/lang/pt-BR/).

## [Não publicado]

### Adicionado

- Suporte opcional a diagramas draw.io em dois níveis: macro da tribo (`.specify/memory/diagrams/`, referenciado em `service-map.json`) e por feature (`specs/<feature>/diagrams/`, referenciado na Macro-Spec e no handoff).
- `prepare-distribution.py` agora inclui `diagrams/macro/` e `diagrams/feature/` no pacote quando existirem, com comandos de cópia e registro em `plan.json`/`source.json`.
- `intake` no Spoke copia os diagramas recebidos e preenche a seção `Diagramas (opcional)` da spec local.
- Documentação: `INSTALACAO-E-USO.md` §19, protocolo de diagramas em `sdd-hub/references/protocol.md` e `sdd-spoke/references/intake.md`.
- Suporte opcional a PRD: `@sdd-hub specify --prd <arquivo>` copia o PRD para `specs/<feature>/prd.*`, referência na Macro-Spec (§1.2) e no handoff (§1), e inclusão no pacote de distribuição (`source.json.prd` e `plan.json`). PRD é insumo de contexto; a Macro-Spec aprovada continua sendo a fonte da verdade.

### Alterado

- Templates `macro-spec.md`, `spec-delta.md`, `service-map.md`/`.json` e `sdd-spoke/templates/spec.md` ganharam campos/seções opcionais de diagrama.
- Playbooks `sdd-hub` e `sdd-spoke` passaram a tratar diagramas como contexto de apoio, com prevalência do texto da spec.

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
