---
name: sdd-spoke
description: Recebe e executa Spec-Deltas delegadas pelo Hub em repositórios Spoke. Detecta se o spec-kit está instalado; se não estiver, cria a estrutura SDD e registra a pendência. Use quando o repositório atual for um Spoke ou quando o usuário falar em intake de spec-delegada, handoff recebido, PR de spec ou execução local da spec.
disable-model-invocation: true
triggers:
  - user
metadata:
  opencode/autoinvoke: false
  sdd/version: "1.0.0"
---

# SDD Spoke — playbook

> **Multiagente:** o prefixo muda por ferramenta — OpenCode `@sdd-spoke`, Claude Code/Cursor/Devin/Copilot/Windsurf `/sdd-spoke`, Codex `$sdd-spoke`. Os exemplos abaixo usam `@`; troque pelo prefixo da sua ferramenta.
> **Scripts:** `<skills-root>` é o diretório que contém `sdd/`, `sdd-hub/` e `sdd-spoke/`. Veja os caminhos por ferramenta em `sdd/INSTALACAO-E-USO.md` §18.

## Convenção de invocação

```
@sdd-spoke <subcomando> [argumentos]
```

Subcomandos: `intake`, `run`, `gate`, `status`.
Se o repositório não estiver configurado como Spoke, pergunte qual Hub o originou antes de gravar `.specify/sdd/config.json`.

## Regras globais

- Leia `references/intake.md` antes de `intake` ou `run`.
- A spec de origem é sempre `specs/<feature>/spec.md` no **spoke**, gerada a partir do handoff do Hub.
- Se o spec-kit **não** estiver instalado: crie a estrutura SDD, registre a pendência e **não implemente código** sem autorização explícita do usuário.
- Se o spec-kit estiver instalado: **delegue** aos comandos locais `/speckit.*`; não reimplemente plan/tasks/implement neste skill.
- **Nenhuma etapa** (`plan`, `tasks`, `implement`, `converge`) nem ativação de feature flag começa sem `scripts/check-gate.py` retornar `allowed: true`.
- Estado local fica em `.specify/sdd/state.json`; o token de autorização vem em `.specify/sdd/gate.json` (copiado do pacote do Hub). O Spoke **nunca** escreve no repositório do Hub.
- Diagramas são opcionais e viajam no pacote: `diagrams/macro/` → `.specify/memory/diagrams/` e `diagrams/feature/` → `specs/<feature>/diagrams/`. Formatos aceitos: `.drawio`, `.drawio.svg`, `.svg`, `.png`, `.pdf`. São contexto de apoio: em caso de divergência, prevalece o texto da spec.
- PRD é opcional: se o pacote trouxer `prd.*`, copie para `specs/<feature>/prd.*` como contexto somente leitura. A `spec.md` delegada continua sendo a fonte da verdade; divergências são reportadas ao Hub.
- Todo PR de implementação deve citar `Refs: <hub_repo>#<feature>`.

---

## `intake <feature> [hub_repo]`

1. Detecte o spec-kit no repositório: procure `.opencode/commands/speckit.*.md`, `.claude/commands/speckit-*.md` e `.specify/scripts/`.
2. Localize a spec-delegada:
   - arquivo `specs/<feature>/spec.md` já trazido pelo PR; ou
   - `.specify/sdd/source.json` apontando para o Hub; ou
   - pacote do Hub em `specs/<feature>/distribution/<spoke-id>/spec.md` (copie para `specs/<feature>/spec.md`).
3. Ao encontrar o pacote do Hub, copie também:
   - `dependency-graph.json` → `specs/<feature>/dependency-graph.json` (grafo local, usado pelo gate);
   - `gate.json`, se existir → `.specify/sdd/gate.json` (token de autorização). Se não existir, o `run` vai bloquear até `@sdd-hub gate ... --authorize` no Hub + novo PR;
   - `prd.*`, se existir → `specs/<feature>/prd.*` (contexto de produto, somente leitura);
   - `diagrams/macro/`, se existir → `.specify/memory/diagrams/` (diagrama macro da tribo);
   - `diagrams/feature/`, se existir → `specs/<feature>/diagrams/` (diagramas da feature).
   Preencha a seção `Diagramas (opcional)` da spec local com os caminhos copiados; se não houver diagramas, use `N/A`.
4. **Com spec-kit instalado**:
   - valide seções obrigatórias da spec e a presença da constitution;
   - escreva `.specify/sdd/config.json` (`role: spoke`, `hub_repo`, `feature`, `speckit: "installed"`, `wave`, `feature_flag`);
   - informe ao usuário para rodar, **um de cada vez**: `@sdd-spoke run <feature> plan`, `tasks`, `implement`, `converge`.
5. **Sem spec-kit instalado**:
   - crie `specs/<feature>/spec.md` a partir de `templates/spec.md`, preservando integralmente o conteúdo do handoff;
   - crie `.specify/memory/constitution.md` a partir de `templates/constitution.md` (marque como stub se não houver regras locais);
   - crie `specs/<feature>/checklists/requirements.md` com os critérios essenciais;
   - crie `.specify/sdd/pending-speckit.md` a partir do template, com a pendência e o comando sugerido:
     `specify init . --integration opencode` (em repositório existente) ou `specify integration install opencode`;
   - escreva `.specify/sdd/config.json` com `speckit: "pending"`;
   - explique que a execução (`plan`/`tasks`/`implement`) está bloqueada até a instalação. **Não** rode `specify init` automaticamente.
6. Registre o recebimento da spec no estado local:

```powershell
uv run "<skills-root>/sdd-hub/scripts/check-gate.py" `
  --spoke-root "<abs>" --feature "<feature>" --spoke "<spoke-id>" `
  --step spec_received --record
```

7. Relate: origem, wave, feature flag, `depends_on`, token presente ou pendente, arquivos criados e próximo passo.

---

## `run <feature> [step] [escopo]`

`step` ∈ `plan | tasks | implement | converge`. Se omitido, mostre quais etapas ainda não estão em `state.json` e pergunte qual executar.

1. Leia `.specify/sdd/config.json`, `specs/<feature>/spec.md` e `.specify/sdd/state.json`. Se a spec referenciar PRD ou diagramas, leia-os como contexto de apoio — o texto da spec prevalece em caso de divergência.
2. Se `speckit == "pending"` ou os comandos locais não existirem: pare e reforce a pendência de instalação; ofereça apenas orientação.
3. **Cheque o gate antes de cada comando:**

```powershell
uv run "<skills-root>/sdd-hub/scripts/check-gate.py" `
  --spoke-root "<abs>" --feature "<feature>" --spoke "<spoke-id>" --step <step>
```

   Se `allowed: false`, mostre os `blockers` e **não** chame o `/speckit.*`. Bloqueios típicos: token ausente/desatualizado, etapa local anterior incompleta, dependência ainda não convergida no Hub.
4. Se instalado e liberado: delegue ao comando local correspondente (`/speckit.plan`, `/speckit.tasks`, `/speckit.implement` ou `/speckit.converge`), repassando `escopo` quando informado. Não duplique instruções dos comandos locais.
5. Após o comando terminar com sucesso, **registre a etapa**:

```powershell
uv run "<skills-root>/sdd-hub/scripts/check-gate.py" `
  --spoke-root "<abs>" --feature "<feature>" --spoke "<spoke-id>" --step <step> --record
```

6. Antes de ativar qualquer feature flag da wave, rode o mesmo script com `--activation`. Só prossiga se `allowed: true`.
7. Ao final, lembre de citar `Refs: <hub_repo>#<feature>` no PR e de reportar o estado ao Hub (por PR/comentário — o Hub atualiza o `manifest.json`).

---

## `gate <feature> [step] [--activation]`

Mostra o resultado do `check-gate.py` em modo spoke, sem executar nada: token, `depends_on`, etapa local anterior e evidências. Use para diagnosticar um bloqueio antes de pedir ao Hub que reautorize.

---

## `status [feature]`

Mostre: feature, Hub de origem, wave, feature flag, presença do spec-kit, etapas concluídas em `state.json`, token de gate (presente/ausente/desatualizado), pendências e caminho da spec local.
