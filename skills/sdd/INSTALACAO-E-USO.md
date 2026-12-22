# Instalação e uso — skills SDD Multi-Repo

Guia completo para instalar, configurar e operar as skills globais do OpenCode que implementam o fluxo Spec-Driven Development **Hub-and-Spoke** sobre o [Spec Kit oficial do GitHub](https://github.com/github/spec-kit).

## Sumário

1. [Visão geral](#1-visão-geral)
2. [Pré-requisitos](#2-pré-requisitos)
3. [Instalação, atualização e remoção](#3-instalação-atualização-e-remoção)
4. [Estrutura instalada](#4-estrutura-instalada)
5. [Configurar um Hub](#5-configurar-um-hub)
6. [Criar e aprovar uma Macro-Spec](#6-criar-e-aprovar-uma-macro-spec)
7. [Delegar em Spec-Deltas](#7-delegar-em-spec-deltas)
8. [Distribuir via PR](#8-distribuir-via-pr)
9. [Receber no Spoke](#9-receber-no-spoke)
10. [Executar com dependências](#10-executar-com-dependências)
11. [Referência de comandos](#11-referência-de-comandos)
12. [Estado em cada repositório](#12-estado-em-cada-repositório)
13. [Relação com o Spec Kit oficial](#13-relação-com-o-spec-kit-oficial)
14. [Segurança](#14-segurança)
15. [Solução de problemas](#15-solução-de-problemas)
16. [Exemplo ponta a ponta](#16-exemplo-ponta-a-ponta)
17. [Manutenção deste guia](#17-manutenção-deste-guia)
18. [Distribuição para outros dispositivos](#18-distribuição-para-outros-dispositivos)
19. [Diagramas opcionais (draw.io)](#19-diagramas-opcionais-drawio)
20. [PRD opcional](#20-prd-opcional)

---

## 1. Visão geral

- **Hub**: repositório de governança. Guarda o mapa de capacidades, a Macro-Spec aprovada, os handoffs, o grafo de dependências e o status de distribuição. Não implementa código de domínio.
- **Spoke**: repositório de um serviço. Recebe uma Spec-Delta por PR e executa `plan → tasks → implement → converge` localmente.
- **Global** significa apenas que as skills ficam em `~/.config/opencode/skills/` e estão disponíveis em qualquer repositório. **Não existe cadastro global de hubs**: cada repo se autodeclara Hub ou Spoke em `.specify/sdd/config.json`. Qualquer projeto pode virar Hub com `@sdd-hub setup`; quantos hubs existirem funcionam da mesma forma.

Site: `https://github.com/github/spec-kit`.

---

## 2. Pré-requisitos

| Ferramenta | Obrigatória? | Para que |
| :--- | :--- | :--- |
| OpenCode V2 | Sim | Carregar as skills |
| `uv` | Sim | Rodar os scripts `.py` das skills |
| `git` | Sim | Branch/commit/push na distribuição |
| `gh` (GitHub CLI) | Não | Abre PRs automaticamente; sem ele há fallback com URL de compare |
| `specify` (CLI do spec-kit) | Não | Instalar os comandos oficiais no Spoke; a skill **não** instala sozinha |

Verificação no PowerShell:

```powershell
Get-Command opencode, uv, git, specify, gh -ErrorAction SilentlyContinue |
  Select-Object Name, Source
```

É normal `gh` e/ou `specify` não aparecerem — os fluxos têm fallback para ambos.

---

## 3. Instalação, atualização e remoção

### Instalar

As skills são apenas arquivos de texto. Copie/sincronize o diretório `skills/` para:

```
~/.config/opencode/skills/
```

No Windows: `C:\Users\<usuario>\.config\opencode\skills\`.

**Nenhuma alteração em `opencode.jsonc` é necessária.** Não há array `skills` a configurar nem plugins extras.

Após a cópia, o OpenCode recarrega automaticamente. Para confirmar:

- `@sdd` → o roteador deve responder e detectar o papel do repositório atual;
- `@sdd-hub status` e `@sdd-spoke status` devem carregar mesmo fora do contexto certo (elas avisam que o repo não é Hub/Spoke).

`metadata.opencode/autoinvoke: false` está definido em `sdd-hub` e `sdd-spoke`: elas não aparecem para invocação automática do modelo, mas continuam carregáveis explicitamente por `@sdd-hub` / `@sdd-spoke`. O roteador `sdd` é autoinvocável e as carrega via ferramenta `skill` quando necessário.

Os `name` dos frontmatter são `sdd`, `sdd-hub` e `sdd-spoke` (minúsculas, hífens, iguais aos diretórios) para cumprir o padrão Agent Skills. Os mesmos arquivos podem ser instalados em Claude Code, Cursor, Copilot, Codex, Devin, Windsurf e Kiro — veja a [§18](#18-distribuição-para-outros-dispositivos-e-outras-ias). Nos exemplos deste guia, `@` é o prefixo do OpenCode; use `/` na maioria das ferramentas e `$` no Codex.

### Atualizar

Substitua os arquivos em `~/.config/opencode/skills/`. Todo estado do fluxo (`specs/`, `.specify/`) está **dentro dos repositórios**, então atualizar as skills não apaga configuração nem features.

### Remover

Apague `~/.config/opencode/skills/sdd`, `sdd-hub` e `sdd-spoke`. Os artefatos já gerados nos repositórios permanecem intactos.

---

## 4. Estrutura instalada

```
~/.config/opencode/skills/
├── sdd/
│   ├── SKILL.md                  # roteador: detecta hub/spoke no repo atual
│   ├── README.md                 # visão geral
│   └── INSTALACAO-E-USO.md       # este guia
├── sdd-hub/
│   ├── SKILL.md                  # setup | specify | delegate | distribute | gate | status
│   ├── references/
│   │   ├── protocol.md           # regras, impacto, waves, controle de execução
│   │   └── distribution.md       # mecânica de PR e ciclo de gate
│   ├── templates/
│   │   ├── service-map.json      # gatilhos e domínio→repo (fonte da verdade)
│   │   ├── service-map.md        # visão legível do mapa
│   │   ├── constitution.md
│   │   ├── macro-spec.md
│   │   ├── spec-delta.md         # handoff por spoke
│   │   ├── dependency-graph.json # depends_on/gates (fonte da verdade)
│   │   ├── dependency-graph.md
│   │   └── pr-body.md
│   ├── scripts/
│   │   ├── prepare-distribution.py
│   │   └── check-gate.py
│   └── agents/openai.yaml        # Codex: invocação implícita desligada
└── sdd-spoke/
    ├── SKILL.md                  # intake | run | gate | status
    ├── references/intake.md
    ├── templates/
    │   ├── spec.md
    │   ├── constitution.md
    │   └── pending-speckit.md
    └── agents/openai.yaml        # Codex: invocação implícita desligada
```

---

## 5. Configurar um Hub

Abra o repositório que será o Hub no OpenCode e rode:

```
@sdd-hub setup
```

Informe quando perguntado:

- nome curto do Hub (`hub_id`);
- repositório do Hub no GitHub (`owner/nome`);
- capacidades/domínios e seus repositórios;
- caminhos locais dos spokes (`local_path`), se conhecidos — podem ficar vazios e ser preenchidos depois.

O comando cria:

```
.specify/memory/service-map.json   ← gatilhos + domínio→repo (fonte da verdade)
.specify/memory/service-map.md     ← visão legível
.specify/memory/diagrams/          ← diagrama macro da tribo (opcional)
.specify/memory/constitution.md
.specify/sdd/config.json
specs/
```

### `config.json`

```json
{
  "role": "hub",
  "hub_id": "id-curto-do-hub",
  "hub_repo": "owner/tribe-specs",
  "service_map": ".specify/memory/service-map.md",
  "service_map_data": ".specify/memory/service-map.json",
  "spokes": [
    { "id": "servico-a", "repo": "owner/servico-a", "capability": "Capacidade A", "local_path": "../servico-a" }
  ],
  "updated_at": "ISO-8601"
}
```

### `service-map.json` — mapeamento domínio → repositório

Os nomes fictícios abaixo mostram apenas a **forma**; use o vocabulário real do seu domínio:

```json
{
  "version": 1,
  "trigger_rules": [
    {
      "id": "gatilho-1",
      "match": ["termo da demanda", "sinonimo usado pelo time"],
      "spoke_ids": ["servico-a", "servico-b"],
      "why": "justificativa do impacto nos dois serviços"
    }
  ],
  "capabilities": [
    {
      "id": "servico-a",
      "repo": "owner/servico-a",
      "name": "Capacidade A",
      "responsibilities": "o que este serviço faz",
      "triggers": ["gatilho-1"]
    },
    {
      "id": "servico-b",
      "repo": "owner/servico-b",
      "name": "Capacidade B",
      "responsibilities": "o que este serviço faz",
      "triggers": ["gatilho-1"]
    }
  ]
}
```

Validações feitas no `setup`: todo `spoke_ids` existe em `capabilities`, toda capability tem ao menos um trigger e todo `repo` usa `owner/nome`. Mantenha o `.md` sincronizado com o `.json`.

O campo opcional `diagram` em `service-map.json` aponta para o diagrama macro da tribo:

```json
"diagram": {
  "path": ".specify/memory/diagrams/tribo.drawio",
  "title": "Diagrama macro da tribo",
  "notes": "Visão global opcional; service-map.json continua a fonte da verdade."
}
```

Se o usuário não tiver um diagrama macro, remova o campo `diagram` do `.json` e a seção "Diagrama macro da tribo" do `.md`. Veja a [§19](#19-diagramas-opcionais-drawio).

Para criar outro Hub, abra outro repositório e rode `@sdd-hub setup` lá. Não há registro central nem conflito entre hubs.

---

## 6. Criar e aprovar uma Macro-Spec

```
@sdd-hub specify <descrição da demanda>
```

O que acontece:

1. Carrega `config.json`, `constitution.md`, `service-map.json` e `service-map.md`.
2. Casa os termos da demanda com `trigger_rules[].match`. A união dos `spoke_ids` define os candidatos a impactados.
3. Resolve cada id em `capabilities[]` para obter `repo` e `responsibilities`.
4. Cria `specs/<NNN>-<nome-curto>/spec.md` a partir do template, com:
   - contexto e não-escopo;
   - identificadores e campos compartilhados (copiados integralmente para as Spec-Deltas);
   - **Matriz de Impacto** com `trigger_id`, resumo, flag, wave e justificativa;
   - requisitos por domínio (`RF-<SIGLA>-NN`);
   - waves e gates;
   - checklist de qualidade;
   - seção de diagramas opcional (macro da tribo + diagramas da feature).
5. Cria `checklists/requirements.md`.
6. Faz no máximo **3** perguntas de clarificação (prioridade: escopo > segurança > UX > detalhes técnicos).
7. Grava `.specify/sdd/current.json` e **para** para revisão.

Regras importantes:

- Capacidades que não casaram com nenhum gatilho são avaliadas e registradas como "avaliado sem impacto" no checklist. Ausência de integração direta entre serviços **nunca** elimina impacto de negócio.
- Se nenhum gatilho casar, ou a demanda citar domínio ausente do mapa, a skill grava `[LACUNA NO MAPA: ...]` e pergunta. Ela **não inventa repositórios**.
- Diagramas são contexto de apoio: a Seção 7 referencia o macro de `service-map.json.diagram` e os arquivos copiados para `specs/<feature>/diagrams/`. Se não houver nenhum, use `N/A`. O texto da spec prevalece.
- A Macro-Spec nasce `RASCUNHO`. Um humano promove para `EM_REVISAO` e depois `APROVADA` editando o campo `Status` no `spec.md`.

```
RASCUNHO → EM_REVISAO → APROVADA → (delegada)
```

---

## 7. Delegar em Spec-Deltas

```
@sdd-hub delegate <feature>
```

Pré-condição: `Status == APROVADA`. Caso contrário, a skill para.

Saída:

```
specs/<feature>/
├── handoffs/<spoke-id>.md        # uma Spec-Delta por repositório impactado
├── dependency-graph.json          # fonte da verdade das dependências
├── dependency-graph.md            # visão legível
├── diagrams/                      # diagramas opcionais da feature
└── distribution/                  # criado no distribute
```

Cada handoff contém só os requisitos daquela capacidade, mas repete **integralmente** a seção de contratos compartilhados e a Seção 7 (Diagramas), com as referências ao diagrama macro e aos diagramas da feature.

O grafo usa `depends_on` **explícito**, não deduzido da numeração da wave:

```json
{
  "version": 1,
  "feature": "042-exemplo",
  "hub_repo": "owner/tribe-specs",
  "spokes": [
    { "id": "servico-a", "repo": "owner/servico-a", "wave": 1,
      "depends_on": [], "feature_flag": null, "gate": null },
    { "id": "servico-b", "repo": "owner/servico-b", "wave": 2,
      "depends_on": ["servico-a"], "feature_flag": "ff-exemplo",
      "gate": { "required_state": "converged", "evidence": "PR merge + smoke" } }
  ]
}
```

Assim funcionam dependências dentro da mesma wave ou entre waves não consecutivas. Validação:

```powershell
uv run ~/.config/opencode/skills/sdd-hub/scripts/check-gate.py `
  --hub-root "<abs>" --feature "<feature>" --spoke "<qualquer-spoke>" --validate-only
```

Ids duplicados, `depends_on` desconhecido e ciclos são erro. Corrija o grafo antes de distribuir.

O `delegate` também grava `.specify/sdd/manifest.json` com uma entrada por spoke (`status: pending`, `wave`, `feature_flag`, `handoff`).

---

## 8. Distribuir via PR

```
@sdd-hub distribute <feature> [spoke-id]
```

Fluxo:

1. Para cada spoke, `check-gate.py --step spec_received` decide se ele pode **receber** a spec. Se `allowed: false`, mostra os blockers e pula esse spoke.
2. `prepare-distribution.py` grava `specs/<feature>/distribution/<spoke-id>/`:

| Arquivo | Finalidade |
| :--- | :--- |
| `spec.md` | Cópia integral do handoff (spec canônica no spoke) |
| `source.json` | Proveniência: `hub_repo`, `feature`, `spoke_id`, `wave`, `feature_flag` |
| `dependency-graph.json` | Cópia do grafo para validação local |
| `gate.json` | Token de autorização, quando presente |
| `diagrams/macro/` | Opcional: diagrama macro da tribo, de `.specify/memory/diagrams/`. |
| `diagrams/feature/` | Opcional: diagramas da feature, de `specs/<feature>/diagrams/`. |
| `PR-BODY.md` | Corpo do PR com checklist e `Refs: <hub_repo>#<feature>` |
| `plan.json` | Branch, base, arquivos e comandos sugeridos |
| `pending-speckit.md` | Presente quando o spoke ainda não tem spec-kit |

Comando equivalente ao feito pela skill:

```powershell
uv run ~/.config/opencode/skills/sdd-hub/scripts/prepare-distribution.py `
  --hub-root "<abs>" --feature "<feature>" --spoke "<spoke-id>" `
  --skill-root "$env:USERPROFILE\.config\opencode\skills\sdd-hub" `
  [--speckit-pending]
```

O script **não** faz network nem push; apenas marca o manifest como `prepared`.

3. A skill mostra branch `sdd/<feature>/<spoke-id>`, arquivos de destino, repo alvo e corpo do PR, e **pede confirmação**.
4. Após confirmação:
   - com `local_path` válido: `git switch -C` → copy → commit → `git push -u origin` → PR;
   - com `gh`: `gh pr create --base main --head <branch> --body-file PR-BODY.md`;
   - sem `gh`: abre a URL de compare `https://github.com/<owner>/<spoke>/compare/main...<branch>?expand=1` e cola o corpo do PR;
   - sem `gh` e sem `local_path`: mantém `pending_manual` e entrega os comandos de `plan.json`.
5. O status é gravado com `check-gate.py --record-state <estado> [--evidence <url>]`. Nunca marque `pr_created` sem URL confirmada.

---

## 9. Receber no Spoke

Abra o repositório spoke e rode:

```
@sdd-spoke intake <feature> [hub_repo]
```

**Com spec-kit instalado** (detectado por `.opencode/commands/speckit.*.md`, `.claude/commands/speckit-*.md` ou `.specify/scripts/`):

- valida a spec e a constitution;
- grava `.specify/sdd/config.json` com `role: spoke`, `hub_repo`, `feature`, `speckit: installed`, `wave` e `feature_flag`;
- informa os comandos `@sdd-spoke run <feature> <step>` a executar.

**Sem spec-kit instalado**:

- cria `specs/<feature>/spec.md`, `checklists/requirements.md` e `.specify/memory/constitution.md` (stub);
- cria `.specify/sdd/pending-speckit.md` com os comandos de instalação:
  ```powershell
  uv tool install specify-cli
  specify init . --integration opencode
  # ou, se ja houver parte da estrutura .specify/:
  specify integration install opencode
  ```
- grava `config.json` com `speckit: "pending"`;
- **bloqueia** a execução e não roda `specify init` automaticamente.

Em ambos os casos o pacote do Hub é copiado:

```
specs/<feature>/spec.md                  ← Spec-Delta
specs/<feature>/dependency-graph.json    ← grafo local
specs/<feature>/diagrams/                ← diagrams/feature/ do pacote (quando enviado)
.specify/memory/diagrams/                ← diagrams/macro/ do pacote (quando enviado)
.specify/sdd/source.json                 ← proveniência
.specify/sdd/gate.json                   ← token (quando autorizado)
```

E o recebimento é registrado:

```powershell
uv run ~/.config/opencode/skills/sdd-hub/scripts/check-gate.py `
  --spoke-root "<abs>" --feature "<feature>" --spoke "<spoke-id>" `
  --step spec_received --record
```

---

## 10. Executar com dependências

```
@sdd-spoke run <feature> <step> [escopo]
```

`step` ∈ `plan | tasks | implement | converge`. Se omitido, a skill mostra quais etapas faltam no `state.json` e pergunta.

Para **cada etapa**:

1. Roda `check-gate.py --spoke-root <abs> ... --step <step>`.
2. Se `allowed: false`, mostra os `blockers` e **não** chama o `/speckit.*`.
3. Se liberado, delega ao comando oficial correspondente (`/speckit.plan`, `/speckit.tasks`, `/speckit.implement`, `/speckit.converge`).
4. Após sucesso, registra: `check-gate.py --spoke-root <abs> ... --step <step> --record`.
5. Antes de ativar feature flag: `--activation` (só libera se os predecessors fecharem o gate).

### Máquina de estados

```
pending → prepared → pr_created → spec_received → planned → tasked → implemented → converged
```

`blocked` e `failed` são terminais.

### Quem controla o quê

| Lado | Fonte autoritativa | Escrita |
| :--- | :--- | :--- |
| Hub | `dependency-graph.json` + `.specify/sdd/manifest.json` | `--record-state`, `--authorize` |
| Spoke | grafo local + `.specify/sdd/gate.json` + `.specify/sdd/state.json` | `--record` |

O Hub é a autoridade. Quando os predecessors atingem o `required_state`, o Hub emite o token:

```
@sdd-hub gate <feature> <spoke> --authorize
```

Isso grava `specs/<feature>/gates/<spoke>.json` com snapshot dos estados/evidências e vai no pacote de distribuição. O Spoke valida o token contra o grafo local; sem token válido, `run` bloqueia. O Spoke **nunca escreve no repositório do Hub** — reporta conclusão por PR/comentário e o Hub atualiza o manifest.

Token é snapshot com timestamp: se um predecessor regredir ou o PR for reaberto, remova o `gate.json` no Hub e redistribua.

### Flags de `check-gate.py`

| Flag | Uso |
| :--- | :--- |
| `--hub-root <abs>` | Modo Hub (autoridade) |
| `--spoke-root <abs>` | Modo Spoke (valida token local) |
| `--feature <id>` / `--spoke <id>` | Obrigatórios |
| `--step spec_received\|plan\|tasks\|implement\|converge` | Etapa a verificar (padrão `plan`) |
| `--activation` | Verifica só os predecessors, para liberar flag |
| `--authorize` | Hub: emite token (exige `allowed: true`) |
| `--record` | Spoke: grava etapa concluída |
| `--record-state <estado>` | Hub: grava status no manifest |
| `--evidence <texto>` | Evidência junto com `--record-state` |
| `--validate-only` | Só valida integridade do grafo |

Saída: JSON com `allowed`, `blockers` e `evidence`. Código de saída: `0` liberado, `2` bloqueado, `3` erro de uso/IO.

---

## 11. Referência de comandos

### Roteador

| Comando | Efeito |
| :--- | :--- |
| `@sdd` | Detecta Hub/Spoke no repo atual e carrega o playbook |
| `@sdd status` | Visão geral do repo: features, status e pendências |

### Hub

| Comando | Efeito |
| :--- | :--- |
| `@sdd-hub setup` | Cria service-map, constitution e `config.json` |
| `@sdd-hub specify <demanda>` | Cria/atualiza Macro-Spec em `RASCUNHO` |
| `@sdd-hub delegate <feature>` | Gera handoffs, grafo e manifest (exige `APROVADA`) |
| `@sdd-hub distribute <feature> [spoke]` | Prepara e envia PR por spoke (exige confirmação) |
| `@sdd-hub gate <feature> <spoke> [--step <s>] [--activation] [--authorize]` | Verifica/autoriza dependências |
| `@sdd-hub status [feature]` | Features, handoffs, manifest e gates pendentes |

### Spoke

| Comando | Efeito |
| :--- | :--- |
| `@sdd-spoke intake <feature> [hub_repo]` | Recebe a Spec-Delta; cria estrutura SDD se não houver spec-kit |
| `@sdd-spoke run <feature> <step> [escopo]` | Checa gate, delega ao `/speckit.*`, registra etapa |
| `@sdd-spoke gate <feature> [step] [--activation]` | Diagnostica o gate local sem executar nada |
| `@sdd-spoke status [feature]` | Origem, wave, flag, etapas, token e pendências |

---

## 12. Estado em cada repositório

```
<repo-hub>/.specify/
├── memory/
│   ├── constitution.md
│   ├── service-map.md
│   ├── service-map.json
│   └── diagrams/            # diagrama macro da tribo (opcional)
├── sdd/
│   ├── config.json       # role: hub, hub_id, spokes
│   ├── current.json      # feature ativa
│   └── manifest.json     # status, pr_url, gate_evidence
└── templates/

<repo-hub>/specs/<feature>/
├── spec.md               # Macro-Spec
├── dependency-graph.json
├── dependency-graph.md
├── diagrams/             # diagramas opcionais da feature
├── gates/<spoke>.json    # tokens autorizados
├── handoffs/<spoke>.md
├── distribution/<spoke>/
└── checklists/requirements.md

<repo-spoke>/specs/<feature>/
├── spec.md               # Spec-Delta canônica
├── dependency-graph.json
└── diagrams/             # diagramas da feature (quando enviados)

<repo-spoke>/.specify/
├── memory/
│   └── diagrams/         # diagrama macro da tribo (quando enviado)
└── sdd/
    ├── config.json
    ├── source.json
    ├── gate.json
    ├── state.json
    └── pending-speckit.md    # quando aplicável
```

Nada disso fica fora dos repositórios — a única parte global é a pasta de skills.

---

## 13. Relação com o Spec Kit oficial

| Local | Comportamento |
| :--- | :--- |
| **Hub** | As skills são autônomas: não exigem `specify init`, não instalam o CLI e não usam os comandos oficiais para Macro-Spec, handoffs ou PR. |
| **Spoke com spec-kit** | `sdd-spoke run` **delega** a `/speckit.plan`, `/speckit.tasks`, `/speckit.implement` e `/speckit.converge`. As fases não são reimplementadas. |
| **Spoke sem spec-kit** | A skill cria só a estrutura SDD e a pendência. O `specify` nunca é executado automaticamente. |

É uma personalização compatível, não um substituto nem uma dependência no Hub.

---

## 14. Segurança

- Nenhum `git push`, branch remota ou PR sem confirmação explícita.
- O Hub nunca altera código de domínio nem faz push na branch padrão de um spoke.
- O Spoke nunca altera a Macro-Spec nem o manifest do Hub; gaps são corrigidos no Hub com regeneração dos handoffs.
- Diagramas são contexto de apoio: não alteram contratos, requisitos, waves, gates nem o grafo de dependências. Em divergência, prevalece o texto da spec.
- Uma Macro-Spec só é delegada quando `Status == APROVADA`.
- Nenhuma etapa ou ativação de flag sem `allowed: true` do `check-gate.py`.

---

## 15. Solução de problemas

| Sintoma | Causa | Ação |
| :--- | :--- | :--- |
| `grafo ausente: .../dependency-graph.json` | `delegate` não foi rodado ou feature mudou | `@sdd-hub delegate <feature>` |
| `token de gate ausente` | Dependencies ainda não fecharam | No Hub: `@sdd-hub gate <feature> <spoke> --authorize`, depois redistribua o `gate.json` |
| `token desatualizado: depends_on ...` | Grafo mudou depois do token | Revogue e reemita o token |
| `'<spoke>' depende de '<outro>' em 'converged'; estado atual: 'pending'` | Predecessor não terminou | Avance o predecessor até `converged` e reporte ao Hub com `--record-state` |
| `gate exige evidência, mas gate_evidence está vazio` | Predecessor não registrou evidência | `--record-state converged --evidence <url>` no Hub |
| `etapa 'plan' requer 'spec_received'` | PR da spec ainda não foi mergeado | Registre `spec_received` no Hub/Spoke |
| `etapa local anterior não concluída` | Etapa anterior do `/speckit.*` não terminou | Execute a etapa anterior e `--record` |
| `speckit: pending` | CLI não instalada no spoke | Instale com `specify init . --integration opencode` e atualize o `config.json` |
| `gh` não reconhecido | GitHub CLI ausente | Use a URL de compare gerada em `plan.json`; instale `gh` para abertura automática |
| `BOM`/JSON inválido | Arquivo editado por editor que adiciona BOM | Os scripts leem com `utf-8-sig`; corrija o JSON se ainda falhar |
| Vários hubs, "qual hub usar?" | Não há índice global | Abra o repositório do Hub desejado no OpenCode — o papel vem do `config.json` local |
| Diagrama não lido ou divergente da spec | Exportação ilegível, formato fora da lista ou spec desatualizada | Use o `.drawio` original; o texto da spec prevalece. Reporte a divergência ao Hub e regenere o handoff |

---

## 16. Exemplo ponta a ponta

Nomes fictícios, apenas para mostrar a sequência:

```text
# No Hub (repo owner/tribe-specs)
@sdd-hub setup
   → hub_id: tribe-exemplo
   → capacidades: servico-a (owner/servico-a), servico-b (owner/servico-b)
   → gatilho "nova regra compartilhada" impacta servico-a e servico-b
   → opcional: diagrama macro em .specify/memory/diagrams/ + campo diagram no service-map.json

@sdd-hub specify nova regra compartilhada com validacao e exibicao
   → opcional: diagrama da feature em specs/001-nova-regra/diagrams/
   → revisar spec.md; promover Status para APROVADA

@sdd-hub delegate 001-nova-regra
   → handoffs/servico-a.md, handoffs/servico-b.md
   → dependency-graph.json: servico-b depends_on servico-a (gate: converged)

@sdd-hub distribute 001-nova-regra
   → checa spec_received, prepara pacotes (inclui diagrams/ quando existem), pede confirmacao, abre PRs

# No Spoke servico-a
@sdd-spoke intake 001-nova-regra
@sdd-spoke run 001-nova-regra plan
@sdd-spoke run 001-nova-regra tasks
@sdd-spoke run 001-nova-regra implement
@sdd-spoke run 001-nova-regra converge
   → reporta conclusao ao Hub por PR; Hub roda:
     check-gate.py --hub-root <abs> --feature 001-nova-regra \
       --spoke servico-a --record-state converged --evidence <url-do-PR>

# De volta ao Hub
@sdd-hub gate 001-nova-regra servico-b --authorize
@sdd-hub distribute 001-nova-regra servico-b
   → PR com gate.json atualizado

# No Spoke servico-b
@sdd-spoke intake 001-nova-regra
@sdd-spoke run 001-nova-regra plan
   ... até converge
@sdd-hub gate 001-nova-regra servico-b --activation   → libera a feature flag
```

---

## 17. Manutenção deste guia

**Regra:** sempre que qualquer arquivo das skills for alterado — `SKILL.md`, `references/`, `templates/`, `scripts/` ou este guia — este documento deve ser atualizado **no mesmo ajuste**, antes de considerar a mudança concluída.

Checklist para cada alteração:

- [ ] Comandos novos ou renomeados → atualizar a [Referência de comandos](#11-referência-de-comandos) e o [exemplo ponta a ponta](#16-exemplo-ponta-a-ponta).
- [ ] Arquivo novo/removido → atualizar a [Estrutura instalada](#4-estrutura-instalada) e o [Estado em cada repositório](#12-estado-em-cada-repositório).
- [ ] Flags de script novas/alteradas → atualizar [Flags de `check-gate.py`](#10-executar-com-dependências), os comandos do `prepare-distribution.py` e a [Solução de problemas](#15-solução-de-problemas).
- [ ] Mudança de comportamento → atualizar a seção do fluxo correspondente, a [Relação com o Spec Kit oficial](#13-relação-com-o-spec-kit-oficial) e a [Segurança](#14-segurança).
- [ ] Novo pré-requisito → atualizar [Pré-requisitos](#2-pré-requisitos).
- [ ] Novo erro conhecido → adicionar linha na [Solução de problemas](#15-solução-de-problemas).
- [ ] Novo prefixo/ferramenta de IA → atualizar a tabela de diretórios e a portabilidade do frontmatter na [§18](#18-distribuição-para-outros-dispositivos-e-outras-ias), o `README.md` e os avisos de invocação nos três `SKILL.md`.

Este arquivo é a documentação canônica de instalação e uso. `README.md` contém apenas o resumo e o link para cá.

---

## 18. Distribuição para outros dispositivos e outras IAs

As skills são **Agent Skills**: um padrão aberto (`SKILL.md` + `scripts/` + `references/` + `templates/`) aceito por OpenCode, Claude Code, Cursor, GitHub Copilot, Codex, Devin, Windsurf e Kiro. Portanto, **o mesmo conjunto de arquivos serve para todas**; o que muda é o diretório de instalação, o prefixo de invocação e uma ou outra chave de frontmatter.

Todo estado do fluxo (`specs/`, `.specify/`) continua dentro dos repositórios. Reinstalar em outro dispositivo — ou em outra IA — não perde nada e não exige cadastro nem migração.

### Diretórios por ferramenta

| Ferramenta | Escopo global (usuário) | Escopo de projeto | Invocação | Observações |
| :--- | :--- | :--- | :--- | :--- |
| **OpenCode** | `~/.config/opencode/skills/` | — | `@sdd`, `@sdd-hub` | `metadata.opencode/autoinvoke: false` em `sdd-hub`/`sdd-spoke` |
| **Claude Code** | `~/.claude/skills/` | `.claude/skills/` | `/sdd`, `/sdd-hub` | `disable-model-invocation: true` mantém `hub`/`spoke` manuais |
| **Cursor** | `~/.agents/skills/` **ou** `~/.cursor/skills/` | `.agents/skills/` **ou** `.cursor/skills/` | `/sdd`, `/sdd-hub` | `~/.agents/skills/` é lido pelas duas superfícies (Agents Window e Terminal) |
| **OpenAI Codex** | `~/.agents/skills/` | `.agents/skills/` | `$sdd`, `$sdd-hub` ou `/skills` | aceita symlinks; `agents/openai.yaml` controla invocação implícita |
| **GitHub Copilot** | `~/.agents/skills/` ou `~/.copilot/skills/` | `.agents/skills/`, `.github/skills/` | `/sdd`, `/sdd-hub` | `gh skill` também instala skills de repositórios |
| **Devin CLI / Desktop** | `~/.agents/skills/` ou `~/.config/devin/skills/` (Windows: `%APPDATA%\devin\skills\`) | `.agents/skills/`, `.devin/skills/`, `.windsurf/skills/` | `/sdd`, `@skills:sdd` | `triggers: [user]` mantém manual; também lê `.claude/skills/` e `.github/skills/` |
| **Windsurf** | `~/.codeium/<canal>/skills/` | `.windsurf/skills/` | `/sdd` | `<canal>` = `windsurf`, `windsurf-next` ou `windsurf-insiders` |
| **Kiro** | `~/.kiro/skills/` | `.kiro/skills/` | `/sdd` | mesmo formato `SKILL.md` |

**Convergência:** `~/.agents/skills/` atende Cursor, Codex, Copilot e Devin ao mesmo tempo. OpenCode e Claude Code precisam de cópias em seus diretórios próprios. Para um único `git pull` atualizar todas, use symlinks/junctions apontando para o clone.

### Portabilidade do `SKILL.md`

Os três `SKILL.md` foram normalizados para o padrão:

- `name` em minúsculas com hífens e **igual ao nome do diretório** (`sdd`, `sdd-hub`, `sdd-spoke`).
- `description` explica o que faz e quando usar.
- `disable-model-invocation: true` (Claude Code/Cursor) e `triggers: [user]` (Devin) em `sdd-hub`/`sdd-spoke` — o roteador `sdd` continua autoinvocável.
- `metadata.opencode/autoinvoke: false` mantém o comportamento no OpenCode.
- `agents/openai.yaml` com `policy.allow_implicit_invocation: false` pode ser usado no Codex sem afetar as outras ferramentas.

Os playbooks usam o marcador `<skills-root>` para os scripts. Substitua pelo diretório da ferramenta correspondente:

| Ferramenta | `<skills-root>` (global) |
| :--- | :--- |
| OpenCode | `~/.config/opencode/skills` |
| Claude Code | `~/.claude/skills` |
| Cursor / Codex / Copilot / Devin | `~/.agents/skills` |
| Windsurf | `~/.codeium/<canal>/skills` |
| Kiro | `~/.kiro/skills` |

Exemplo (Claude Code):

```text
uv run "~/.claude/skills/sdd-hub/scripts/check-gate.py" \
  --hub-root "<abs>" --feature "<feature>" --spoke "<spoke>" --validate-only
```

### Pacote de distribuição

Layout do repositório:

```
sdd-multi-repo-skills/
├── skills/
│   ├── sdd/            # SKILL.md, README.md, INSTALACAO-E-USO.md
│   ├── sdd-hub/        # SKILL.md, references/, templates/, scripts/
│   └── sdd-spoke/      # SKILL.md, references/, templates/
├── install.ps1         # Windows
├── install.sh          # macOS/Linux
├── sync-skills.ps1     # atualiza skills/ a partir do OpenCode local
├── VERSION
├── CHANGELOG.md
└── README.md
```

Instalar **todas** as ferramentas suportadas no Windows:

```powershell
git clone <url-do-repo> "$env:USERPROFILE\.config\opencode\sdd-skills"
powershell -ExecutionPolicy Bypass -File `
  "$env:USERPROFILE\.config\opencode\sdd-skills\install.ps1" -Agent all
```

Escolher ferramentas e escopo:

```powershell
# apenas OpenCode + Claude Code, no usuário
.\install.ps1 -Agent opencode,claude

# apenas diretório de projeto (time): .agents/skills/, .claude/skills/, .github/skills/ ...
.\install.ps1 -Agent all -Scope project -ProjectRoot "C:\repo\do\time"

# macOS/Linux
./install.sh --agent agents,codex --scope user
```

O instalador:

- copia somente `sdd`, `sdd-hub` e `sdd-spoke` para cada destino;
- **preserva** outras skills e outros arquivos de configuração;
- sobrescreve os três diretórios; `-Force`/`--force` faz instalação limpa (remove o conteúdo anterior antes de copiar);
- valida os três `SKILL.md` e os arquivos `.json`/`.py`;
- imprime os prefixos de invocação de cada ferramenta instalada.

Atualização: `git pull` no clone e rodar o instalador novamente. Para atualizar o pacote a partir das skills já instaladas no OpenCode, rode `sync-skills.ps1`.

### Alternativa: symlink/junction (uma única fonte)

```powershell
git clone <url-do-repo> "$env:USERPROFILE\.config\opencode\sdd-skills"
New-Item -ItemType Junction `
  -Path "$env:USERPROFILE\.config\opencode\skills\sdd" `
  -Target "$env:USERPROFILE\.config\opencode\sdd-skills\skills\sdd"
# repetir para sdd-hub, sdd-spoke, ~/.claude/skills/* e ~/.agents/skills/*
```

Em macOS/Linux use `ln -s`. No Windows, `Junction` funciona sem Developer Mode; `symlink` pode exigir privilégio elevado. Remova o diretório de destino antes de criar o link.

### Alternativa: ZIP de release

Publique um release com os três diretórios compactados e extraia `skills/` para cada destino da tabela. É a opção mais simples, sem histórico local nem atualização incremental.

### Verificação após instalar

```powershell
$roots = @(
  "$env:USERPROFILE\.config\opencode\skills",
  "$env:USERPROFILE\.claude\skills",
  "$env:USERPROFILE\.agents\skills"
)
foreach ($r in $roots) {
  Get-ChildItem "$r\sdd", "$r\sdd-hub", "$r\sdd-spoke" -Filter SKILL.md -ErrorAction SilentlyContinue
}
```

Abra a ferramenta e invoque o roteador com o prefixo dela (`@sdd`, `/sdd` ou `$sdd`). Para validar os scripts sem tocar em repositórios:

```powershell
uv run "$env:USERPROFILE\.agents\skills\sdd-hub\scripts\check-gate.py" `
  --hub-root "<hub>" --feature "<feature>" --spoke "<spoke>" --validate-only
```

### Observações

- O prefixo `@` nos exemplos deste guia é do OpenCode. Use `/` na maioria das ferramentas e `$` no Codex.
- Sessões em nuvem podem não ler skills locais: no Cursor, ative **Sync Skills for Cloud Agents**; no Copilot, use `.github/skills/` ou `.copilot/skills/` em dotfiles; no Codex/Devin, Prefira `.agents/skills/` versionado no repo.
- Comandos oficiais do spec-kit (`/speckit.*`) continuam sendo instalados **separadamente no Spoke**; esta distribuição não instala o CLI.
- Não há segredos nem estado de máquina nas skills, então é seguro versioná-las em repositório privado ou público.
- Mantenha `VERSION`/`CHANGELOG.md` e uma tag por release para saber qual versão cada dispositivo/ferramenta está usando.

---

## 19. Diagramas opcionais (draw.io)

Diagramas são **opcionais** e servem como contexto visual de apoio. Eles nunca substituem contratos, requisitos, waves, flags ou `depends_on` escritos em texto. Em caso de divergência, prevalece o texto da spec e a diferença é reportada ao Hub.

### Os dois níveis

| Nível | Onde fica no Hub | Referência | Quando usar |
| :--- | :--- | :--- | :--- |
| **Macro da tribo** | `.specify/memory/diagrams/` | `service-map.json` → `diagram` (visão legível em `service-map.md`) | Mapear **todos** os componentes envolvidos na tribo, independente de uma feature. |
| **Por feature** | `specs/<feature>/diagrams/` | Seção `Diagramas (opcional)` da Macro-Spec e do handoff | Mostrar os componentes tocados, o fluxo e as fronteiras daquela demanda. |

### Formatos aceitos

| Extensão | Uso |
| :--- | :--- |
| `.drawio` | XML nativo — original editável; preferido para leitura estrutural (rótulos, conexões, grupos). |
| `.drawio.svg` / `.svg` | Exportação vetorial; legível como texto e visualmente. |
| `.png` / `.jpg` | Exportação raster; útil para conferir o layout visual. |
| `.pdf` | Exportação para revisão/documentação. |

Ao ler um `.drawio`, extraia rótulos de vértices, arestas e grupos. Para conferir o desenho, abra a exportação em `.png`/`.svg`.

### Como ativar

1. No Hub, rode `@sdd-hub setup` e informe o arquivo macro quando perguntado — ou copie-o depois para `.specify/memory/diagrams/` e preencha `diagram` em `service-map.json` e a seção no `service-map.md`.
2. Ao rodar `@sdd-hub specify <demanda>`, forneça os diagramas da feature; a skill os copia para `specs/<feature>/diagrams/` e preenche a Seção 7 da Macro-Spec. Se não houver, use `N/A`.
3. `@sdd-hub delegate <feature>` replica as referências em cada handoff.
4. `@sdd-hub distribute <feature> [spoke]` inclui `diagrams/macro/` e `diagrams/feature/` no pacote quando existirem.
5. No Spoke, `@sdd-spoke intake <feature>` copia os diagramas para `.specify/memory/diagrams/` e `specs/<feature>/diagrams/` e preenche a seção local. `@sdd-spoke run` usa o diagrama apenas como contexto.

Se nenhum diagrama existir, nada muda no fluxo: campos/seções ficam ausentes ou `N/A`.

---

## 20. PRD opcional

O PRD (Product Requirements Document) é **opcional** e serve como insumo de produto. Ele ajuda a compor a Macro-Spec, mas **não** substitui a spec aprovada como fonte da verdade para delegação, contratos, waves, gates e requisitos rastreáveis (`RF-<SIGLA>-NN`). Em caso de divergência, prevalece a Macro-Spec e a diferença é reportada ao Hub.

### Como ativar

1. No Hub, rode `@sdd-hub specify <demanda> --prd <arquivo>` (ou forneça o arquivo quando a skill perguntar). A skill lê o PRD e o copia para `specs/<feature>/prd.*` (por exemplo `prd.md`).
2. A Macro-Spec referencia o PRD na Seção 1.2 e registra no checklist se os requisitos relevantes foram mapeados.Detalhes de implementação presentes no PRD não viram requisitos automáticos.
3. `@sdd-hub delegate <feature>` replica a referência ao PRD em cada handoff (Seção 1).
4. `@sdd-hub distribute <feature> [spoke]` inclui `prd.*` no pacote quando existir; `source.json` registra o nome em `prd` e `plan.json` lista o arquivo.
5. No Spoke, `@sdd-spoke intake <feature>` copia o PRD para `specs/<feature>/prd.*` como contexto somente leitura. `@sdd-spoke run` lê o PRD apenas se a spec o referenciar; a spec continua prevalecendo.

Se não houver PRD, nenhum campo ou arquivo é criado — o fluxo permanece idêntico.
