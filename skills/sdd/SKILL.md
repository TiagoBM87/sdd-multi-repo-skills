---
name: sdd
description: Roteador do fluxo Spec-Driven Development Hub-and-Spoke. Detecta se o repositório atual é Hub ou Spoke e carrega o playbook correto. Use quando o usuário mencionar SDD, spec-kit, macro-spec, spec-delta, service-map, handoffs, delegação de specs, waves ou relação Hub/Spoke.
metadata:
  sdd/version: "1.0.0"
---

# SDD Multi-Repo — roteador

> **Multiagente:** o prefixo de invocação muda por ferramenta — OpenCode `@sdd`, Claude Code/Cursor/Devin/Copilot/Windsurf `/sdd`, Codex `$sdd` (ou `/skills`). Os exemplos abaixo usam `@`; troque pelo prefixo da sua ferramenta.
> **Scripts:** `<skills-root>` é o diretório que contém `sdd/`, `sdd-hub/` e `sdd-spoke/`. Veja os caminhos por ferramenta em `sdd/INSTALACAO-E-USO.md` §18.

Este skill não executa o fluxo diretamente. Ele **descobre o contexto no próprio repositório** e carrega o playbook correspondente.

## 1. Descubra o contexto

1. Considere `CWD` o diretório de trabalho atual do OpenCode.
2. Se `CWD/.specify/sdd/config.json` existir, leia o campo `role` (`hub` ou `spoke`).
3. Se não existir:
   - presença de `.specify/memory/service-map.md` sugere **Hub**;
   - presença de `.specify/sdd/source.json` sugere **Spoke**;
   - na dúvida, pergunte ao usuário antes de continuar.
4. **Não existe cadastro global de hubs.** Cada repositório é autocontido: a parte global é apenas a disponibilidade destas skills e a capacidade de `setup` criar um Hub em qualquer repo. Novos hubs surgem quando alguém roda `@sdd-hub setup` neles.
5. Se o usuário citar outro Hub, pergunte o caminho absoluto ou o repositório dele. Nunca tente adivinhar hubs em outros diretórios.

## 2. Carregue o playbook

| Contexto | Ação |
| --- | --- |
| `role == hub` | Carregue a skill `sdd-hub`, repassando a mensagem original do usuário. |
| `role == spoke` | Carregue a skill `sdd-spoke`, repassando a mensagem original do usuário. |
| Sem `role` e sem indícios | Sugira `@sdd-hub setup` (criar um Hub aqui) ou `@sdd-spoke intake` (receber uma spec-delegada aqui). |
| Usuário pediu "status" | Leia `config.json`, `specs/` e `manifest.json` do repositório atual; mostre features, status e pendências. |

Para carregar uma skill, use a ferramenta `skill` com o ID exato: `sdd-hub` ou `sdd-spoke`.

## 3. Regras invariáveis

- Idioma de todos os artefatos: **pt-BR**.
- Respeite `.specify/memory/constitution.md` do repositório em qualquer decisão.
- **Nunca** altere código de aplicação neste roteador; apenas artefatos SDD.
- **Nunca** faça `git push`, crie branch remota ou abra PR sem confirmar explicitamente com o usuário.
- Todo estado do fluxo (`specs/`, `.specify/`, `manifest.json`) fica **dentro do repositório**. A skill global não grava nada fora dele.
- Uma Macro-Spec só pode ser delegada quando seu `Status` for `APROVADA`.

## 4. Ajuda rápida

```
@sdd                       → detecta o papel do repo e mostra o que fazer
@sdd status                → visão geral do repo atual: features e pendências
@sdd-hub setup             → transforma este repo em um Hub
@sdd-hub specify <texto>   → cria/atualiza uma Macro-Spec
@sdd-hub delegate <feature>→ gera handoffs/ e dependency-graph.md
@sdd-hub distribute <feature> → prepara e envia PRs para os spokes
@sdd-hub gate <feature> <spoke> → verifica/autoriza dependências e flag
@sdd-spoke intake <feature>→ recebe uma spec-delegada via PR
@sdd-spoke run <feature> <step> → executa uma etapa após checar o gate
```
