---
name: sdd-hub
description: Opera o repositório Hub do fluxo SDD multi-repo — configura o service-map, cria Macro-Specs, decompõe em Spec-Deltas por serviço e distribui cada uma via PR. Use quando o repositório atual for um Hub ou quando o usuário pedir macro-spec, delegação, handoffs, waves ou distribuição de specs.
disable-model-invocation: true
triggers:
  - user
metadata:
  opencode/autoinvoke: false
  sdd/version: "1.0.0"
---

# SDD Hub — playbook

> **Multiagente:** o prefixo muda por ferramenta — OpenCode `@sdd-hub`, Claude Code/Cursor/Devin/Copilot/Windsurf `/sdd-hub`, Codex `$sdd-hub`. Os exemplos abaixo usam `@`; troque pelo prefixo da sua ferramenta.
> **Scripts:** `<skills-root>` é o diretório que contém `sdd/`, `sdd-hub/` e `sdd-spoke/`. Veja os caminhos por ferramenta em `sdd/INSTALACAO-E-USO.md` §18.

## Convenção de invocação

```
@sdd-hub <subcomando> [argumentos]
```

Subcomandos: `setup`, `specify`, `delegate`, `distribute`, `gate`, `status`.
Se o usuário não informar um subcomando, mostre a lista e pergunte qual deseja executar.
Se o repositório atual não estiver configurado como Hub, pergunte ao usuário: configurar este repositório (`setup`) ou informar o caminho absoluto de outro Hub. Não existe cadastro global de hubs.

## Regras globais

- Leia `references/protocol.md` antes de `specify`, `delegate` ou `distribute`.
- Idioma: pt-BR. Nomenclatura de feature: `NNN-short-name` (NNN = próximo número livre em `specs/`).
- Toda Macro-Spec nasce com `Status: RASCUNHO`; o usuário a promove para `EM_REVISAO` e depois `APROVADA`.
- `delegate` exige `Status: APROVADA`.
- `distribute` exige confirmação explícita antes de qualquer push/PR.
- Dependência nunca é deduzida só do número da wave: `depends_on` é declarado na Macro-Spec aprovada e validado em `dependency-graph.json`.
- Nenhuma etapa de desenvolvimento nem ativação de flag é liberada sem `scripts/check-gate.py` retornar `allowed: true`.
- Diagramas são opcionais e têm dois níveis: **macro da tribo** (`.specify/memory/diagrams/`, referenciado por `service-map.json`) e **por feature** (`specs/<feature>/diagrams/`, referenciado na Macro-Spec e no handoff). Formatos aceitos: `.drawio` (XML), `.drawio.svg`, `.svg`, `.png`, `.pdf`. O texto da spec continua sendo a fonte da verdade; em caso de conflito, prevalece o texto.
- PRD é opcional: se o usuário fornecer um arquivo de produto (por exemplo `prd.md`), copie-o para `specs/<feature>/prd.*`, referencie-o na Macro-Spec (§1.2) e no handoff (§1) e inclua-o no pacote de distribuição. PRD é insumo; a Macro-Spec aprovada continua sendo a fonte da verdade para delegação, contratos, waves e gates.
- Nunca modifique código de aplicação: apenas `.specify/` e `specs/` deste repositório.

---

## `setup` — criar/configurar um Hub

1. Verifique se `.specify/sdd/config.json` já existe. Se existir, mostre o conteúdo e pergunte antes de sobrescrever.
2. Crie `.specify/memory/`, `.specify/memory/diagrams/`, `.specify/templates/`, `.specify/sdd/`, `specs/`.
3. Copie `templates/service-map.md` para `.specify/memory/service-map.md` **e** `templates/service-map.json` para `.specify/memory/service-map.json`. Preencha ambos com o mesmo conteúdo, usando o vocabulário real do domínio do usuário: os `{{PLACEHOLDERS}}` e quaisquer exemplos dos templates são apenas a forma do esquema, não conhecimento de domínio. O `.json` é a **fonte da verdade** para gatilhos e para o mapa domínio→repositório; o `.md` é a visão legível. Se o usuário tiver um diagrama macro da tribo, copie-o para `.specify/memory/diagrams/`, preencha `diagram.path`/`title`/`notes` no `.json` e a seção "Diagrama macro da tribo" no `.md`. Se não houver, remova o campo `diagram` do `.json` e a seção do `.md` — é opcional.
4. Valide o JSON: todo `spoke_ids` em `trigger_rules` existe em `capabilities`; toda capability tem ao menos um trigger; cada `repo` usa `owner/nome`. Se o usuário não souber listar tudo, deixe esqueleto com `TODO` explícito.
5. Copie `templates/constitution.md` para `.specify/memory/constitution.md` e ajuste com as regras locais.
6. Escreva `.specify/sdd/config.json`, gerando `spokes` a partir de `capabilities` do JSON (`local_path` fica vazio até o usuário informar):

```json
{
  "role": "hub",
  "hub_id": "id-curto-do-hub",
  "hub_repo": "owner/tribe-specs",
  "service_map": ".specify/memory/service-map.md",
  "service_map_data": ".specify/memory/service-map.json",
  "spokes": [
    { "id": "spoke-a", "repo": "owner/spoke-a", "capability": "Nome da capacidade", "local_path": "" }
  ],
  "updated_at": "ISO-8601"
}
```

7. Relate o que foi criado, lembre que "Macro-Specs só podem ser delegadas após aprovação" e peça os `local_path` conhecidos. Para criar outro Hub, rode este mesmo `setup` em outro repositório — não há registro central.

---

## `specify <descrição> [--prd <arquivo>]` — criar/atualizar Macro-Spec

1. Carregue `.specify/sdd/config.json`, `.specify/memory/constitution.md`, `.specify/memory/service-map.json` (fonte da verdade) e `.specify/memory/service-map.md` (visão legível). Se `service-map.json.diagram` existir, leia também o arquivo indicado em `.specify/memory/diagrams/` como contexto global. Se o usuário informar `--prd <arquivo>`, leia-o como insumo de produto e copie-o para `specs/<feature>/prd.<ext>` (use `prd.md` quando o original já for Markdown). Se o `.json` não existir, pare e peça `@sdd-hub setup`.
2. Aplique o algoritmo de `references/protocol.md`: casar `trigger_rules[].match` com os fatos da demanda, resolver `spoke_ids` em `capabilities[]` e registrar incluso as capacidades avaliadas sem impacto. Inclua os requisitos do PRD entre os fatos da demanda quando houver PRD. **Não** use vocabulário de domínio de exemplos ou de outra spec.
3. Calcule `NNN` varrendo `specs/`; gere um nome curto de 2–4 palavras em kebab-case.
4. Crie `specs/<feature>/`, copie `templates/macro-spec.md` para `spec.md` e preencha **todas** as seções:
   - **1. Contexto**: problema, objetivo, PRD (quando houver), escopo e não-escopo.
   - **2. Contratos**: identificadores e campos compartilhados do domínio, com `contracts/<feature>/schema.yaml` quando houver contrato formal (ou `N/A` justificado).
   - **3. Matriz de impacto**: uma linha por capacidade impactada, com `trigger_id`, resumo, flag/wave e justificativa. Ausência de integração direta **não** remove impacto de negócio.
   - **4. Requisitos por domínio**: apenas capacidades impactadas, com IDs `RF-<SIGLA>-NN` usando a sigla definida pelo time.
   - **5. Waves**: quantas o domínio exigir; a primeira retrocompatível, as seguintes bloqueadas até o gate da anterior. Nomeie flags com o padrão adotado pelo Hub.
   - **6. Qualidade**: status `RASCUNHO`, autor, data, checklist preenchida (incluindo as capacidades avaliadas sem impacto e o mapeamento dos requisitos do PRD, quando houver).
   - **7. Diagramas (opcional)**: referencie `service-map.json.diagram` (macro da tribo) e, se houver, copie os diagramas da feature para `specs/<feature>/diagrams/` e liste os caminhos. Se não houver nenhum diagrama, escreva `N/A`.
5. Crie `specs/<feature>/checklists/requirements.md` com os critérios de `references/protocol.md`.
6. Valide a spec. No máximo **3** perguntas de clarificação, priorizando escopo > segurança > UX > detalhes técnicos. Aguarde a resposta e reavalie.
7. Grave `.specify/sdd/current.json` com `{"feature": "<feature>"}` para que os próximos comandos encontrem a feature.
8. Pare e peça revisão. Não rode `delegate` automaticamente.

---

## `delegate <feature>` — gerar Spec-Deltas

1. Localize `specs/<feature>/spec.md`; se omitido, use `.specify/sdd/current.json`.
2. Valide `Status == APROVADA`. Caso contrário, explique o bloqueio e pare.
3. Valide consistência: (a) Matriz de Impacto (§3) ↔ Requisitos por Domínio (§4); (b) todo `trigger_id` aparece em `service-map.json`; (c) todo `spoke-id` impactado existe em `config.spokes` com `repo` e `local_path`; (d) wave/flag batem com o grafo. Divergências devem ser corrigidas na Macro-Spec antes de continuar — nunca invente repositórios.
4. Para cada repositório impactado, copie `templates/spec-delta.md` para `specs/<feature>/handoffs/<spoke-id>.md`, preenchendo metadados (incluindo `trigger_ids`), contexto, referência ao PRD (se houver, em `§1`), contratos (§2 integral), **apenas** a subseção de requisitos daquela capacidade e a Seção 7 (Diagramas), preservando as referências ao diagrama macro e aos diagramas da feature.
5. Gere o grafo de dependências em **dois arquivos**: `templates/dependency-graph.json` → `specs/<feature>/dependency-graph.json` (**fonte da verdade**) e `templates/dependency-graph.md` → `specs/<feature>/dependency-graph.md` (visão legível). Preencha `depends_on`, `gate.required_state` e `gate.evidence` a partir da Seção 5 da Macro-Spec aprovada — **não** deduza dependência apenas do número da wave: se o domínio tiver dependência dentro da mesma wave ou entre waves não consecutivas, reflita isso explicitamente. Confirme com o usuário quando a spec não deixar claro.
6. Valide o grafo antes de gravar o manifest:

```powershell
uv run "<skills-root>/sdd-hub/scripts/check-gate.py" `
  --hub-root "<abs>" --feature "<feature>" --spoke "<qualquer-spoke>" `
  --step plan --validate-only
```

   Corrija `depends_on` desconhecido, ids duplicados e ciclos até o JSON ficar válido.
7. Escreva/atualize `.specify/sdd/manifest.json` com uma entrada por spoke:

```json
{
  "feature": "<feature>",
  "hub_repo": "owner/tribe-specs",
  "spokes": [
    {
      "id": "ms-exemplo",
      "repo": "owner/ms-exemplo",
      "local_path": "../ms-exemplo",
      "wave": 1,
      "feature_flag": null,
      "handoff": "specs/<feature>/handoffs/ms-exemplo.md",
      "status": "pending",
      "pr_url": null
    }
  ]
}
```

8. Relate quantos handoffs foram gerados, mostre o `depends_on` de cada spoke e sugira `@sdd-hub distribute <feature>`.

---

## `distribute <feature> [spoke-id]` — enviar por PR

1. Leia `references/distribution.md` **antes de executar**.
2. Para cada spoke pendente (ou apenas o informado), verifique se ele pode **receber** a spec:

```powershell
uv run "<skills-root>/sdd-hub/scripts/check-gate.py" `
  --hub-root "<abs>" --feature "<feature>" --spoke "<spoke-id>" `
  --step spec_received
```

   Se `allowed: false`, mostre os `blockers` e não envie para esse spoke. A verificação também se aplica aqui: um spoke downstream só recebe a spec quando o gate declarado fechar.
3. Para cada spoke liberado, rode:

```powershell
uv run "<skills-root>/sdd-hub/scripts/prepare-distribution.py" `
  --hub-root "<caminho absoluto do hub>" --feature "<feature>" --spoke "<spoke-id>" `
  --skill-root "<skills-root>/sdd-hub"
```

   O script grava `specs/<feature>/distribution/<spoke-id>/` com `spec.md`, `source.json`, `dependency-graph.json`, o token `gate.json` (quando autorizado), `PR-BODY.md` e `plan.json`, e marca o manifest como `prepared`. Quando existirem, ele também copia `prd.*` (o arquivo de PRD da feature) e os diagramas para `diagrams/macro/` (tribo) e `diagrams/feature/` (feature) dentro do pacote. Ele **não** faz network nem push.
4. Mostre ao usuário o plano: branch `sdd/<feature>/<spoke-id>`, arquivos de destino, repo alvo e corpo do PR. **Peça confirmação antes de continuar.**
5. Após confirmação, siga o procedimento de `references/distribution.md`:
   - com `local_path` válido: branch local → commit → push → PR (`gh` se disponível, senão URL de compare);
   - sem `local_path` e com `gh`: Use a API do GitHub (Git Data) ou `gh repo clone` em temp;
   - sem `gh` e sem caminho local: mantenha `pending_manual`, entregue o pacote e os comandos prontos.
6. Atualize `manifest.json` com `status` e `pr_url` de cada spoke via `check-gate.py --record-state <estado> [--evidence <url>]`; nunca marque `pr_created` sem URL confirmada.

---

## `gate <feature> <spoke> [--step <etapa>] [--activation] [--authorize]`

Controle de dependências no Hub. Sem `--authorize`, apenas informa:

```powershell
uv run "<skills-root>/sdd-hub/scripts/check-gate.py" `
  --hub-root "<abs>" --feature "<feature>" --spoke "<spoke-id>" `
  [--step spec_received|plan|tasks|implement|converge] [--activation]
```

- `--step` verifica a etapa anterior do próprio spoke **e** os `depends_on` declarados no grafo.
- `--activation` verifica apenas se todos os predecessores atingiram o `gate.required_state` com evidência — use antes de liberar a feature flag.
- `--authorize` só funciona se `allowed: true`. Grava `specs/<feature>/gates/<spoke-id>.json` com um snapshot dos estados/evidências e marca `gate_authorized: true` no manifest. Esse token vai no pacote de distribuição e é o que o Spoke valida localmente.

Se um predecessor regredir ou o PR for reaberto, **revoque** o token (remova o `gate.json` do Hub e redistribua): o token é um snapshot com data, não uma consulta remota.

## `status [feature]`

Mostre: features em `specs/`, status da Macro-Spec, handoffs gerados, entradas do manifest (spoke, wave, status, PR), `depends_on`/gates pendentes e pendências de instalação do spec-kit nos spokes.
