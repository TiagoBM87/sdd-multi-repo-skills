# SDD Multi-Repo — skills globais

Personalização do [Spec Kit](https://github.com/github/spec-kit) para um fluxo **Hub-and-Spoke**, instalada globalmente no OpenCode e utilizável em qualquer repositório.

## O que "global" significa aqui

As **skills** ficam em `~/.config/opencode/skills/` e estão disponíveis em qualquer repo. **Não há cadastro global de hubs nem estado central**: cada repositório é autocontido e se declara Hub ou Spoke em `.specify/sdd/config.json`.

Qualquer projeto pode se tornar um Hub executando `@sdd-hub setup` nele. Novos hubs surgem naturalmente, cada um com seu `.specify/` e `specs/`, sem registro prévio.

As skills seguem o padrão aberto **Agent Skills** e também podem ser instaladas em Claude Code, Cursor, GitHub Copilot, Codex, Devin, Windsurf e Kiro (`@` no OpenCode, `/` na maioria, `$` no Codex). Veja a [§18 do guia](./INSTALACAO-E-USO.md#18-distribuição-para-outros-dispositivos-e-outras-ias).

## Relação com o Spec Kit oficial do GitHub

- **No Hub**: as skills desta pasta são autônomas. Elas **não exigem** `specify init`, não instalam o CLI e não usam os comandos oficiais para criar Macro-Specs ou handoffs. Isso é necessário para funcionar em qualquer repo sem preparação prévia.
- **No Spoke**: quando o spec-kit oficial estiver instalado (`/speckit.plan`, `/speckit.tasks`, `/speckit.implement`), a skill `sdd-spoke` **delega a ele** — ela não reimplementa essas fases.
- **Sem spec-kit no Spoke**: a skill cria apenas a estrutura SDD e `.specify/sdd/pending-speckit.md`, registrando a pendência de instalação. O `specify` **não é executado automaticamente**.

Ou seja: é uma personalização compatível com o Spec Kit oficial, não uma dependência dele.

## Skills instaladas

| ID | Papel | Invocação |
| --- | --- | --- |
| `sdd` | Roteador — detecta hub/spoke no repo atual | `@sdd`, `@sdd status` |
| `sdd-hub` | Macro-Spec, service-map, handoffs, gates e distribuição via PR | `@sdd-hub setup \| specify \| delegate \| distribute \| gate \| status` |
| `sdd-spoke` | Recebimento da Spec-Delta e execução local com gate | `@sdd-spoke intake \| run \| gate \| status` |

Nenhuma alteração em `opencode.jsonc` é necessária.

📖 **Guia completo:** [INSTALACAO-E-USO.md](./INSTALACAO-E-USO.md) — pré-requisitos, instalação, configuração do Hub, fluxo completo, referência de comandos, controle de dependências e solução de problemas.

Toda alteração nas skills deve atualizar esse guia no mesmo ajuste (regra em §17 do guia).

## Mapeamento domínio → repositório

Fica no Hub, em dois arquivos sincronizados:

- `.specify/memory/service-map.json` — **fonte da verdade**. Contém `trigger_rules` (`id`, `match`, `spoke_ids`, `why`) e `capabilities` (`id`, `repo`, `name`, `responsibilities`, `triggers`).
- `.specify/memory/service-map.md` — visão legível para humanos.

As regras são escritas com o vocabulário do domínio de cada Hub; os templates trazem apenas `{{PLACEHOLDERS}}` e nenhum domínio pré-definido. Durante `@sdd-hub specify`, as regras que casam com a demanda produzem os `spoke_ids` impactados, registrados como `trigger_id` na Matriz de Impacto da Macro-Spec. `@sdd-hub delegate` usa somente essa Matriz aprovada — não reinterpretam o mapa.

## Diagramas opcionais (draw.io)

Além do mapa textual, o Hub pode guardar dois níveis de diagrama:

- **Macro da tribo:** `.specify/memory/diagrams/`, referenciado por `service-map.json` → `diagram`. Mapeia **todos** os componentes envolvidos na tribo.
- **Por feature:** `specs/<feature>/diagrams/`, referenciado na Macro-Spec e no handoff.

Formatos aceitos: `.drawio` (XML), `.drawio.svg`, `.svg`, `.png`, `.pdf`. Diagramas são contexto de apoio — contratos, requisitos e dependências continuam válidos apenas no texto da spec. Veja a [§19 do guia](./INSTALACAO-E-USO.md#19-diagramas-opcionais-drawio).

## PRD opcional

O Hub também pode receber um PRD em `specs/<feature>/prd.*` (via `@sdd-hub specify <demanda> --prd <arquivo>`). Ele é insumo de produto e viaja no pacote de distribuição como contexto somente leitura; a Macro-Spec aprovada continua sendo a fonte da verdade para requisitos, contratos, waves e gates. Veja a [§20 do guia](./INSTALACAO-E-USO.md#20-prd-opcional).

## Estado — tudo dentro do repositório

```
<repo-hub>/.specify/
├── memory/
│   ├── constitution.md
│   ├── service-map.md       ← visão legível
│   ├── service-map.json     ← gatilhos e domínio→repo (fonte da verdade)
│   └── diagrams/            ← diagrama macro da tribo (opcional)
├── sdd/
│   ├── config.json          ← role: hub, hub_id, spokes
│   ├── current.json         ← feature ativa
│   └── manifest.json        ← status de distribuição por spoke
└── templates/

<repo-hub>/specs/<feature>/
├── spec.md                  ← Macro-Spec
├── dependency-graph.json    ← depends_on/gates (fonte da verdade)
├── dependency-graph.md      ← visão legível
├── gates/<spoke>.json       ← token autorizado pelo Hub
├── handoffs/<spoke>.md
├── diagrams/                ← diagramas opcionais da feature
├── distribution/<spoke>/    ← pacote pré-PR
└── checklists/requirements.md

<repo-spoke>/specs/<feature>/
├── spec.md                  ← Spec-Delta canônica
└── dependency-graph.json    ← cópia do grafo para validar o token

<repo-spoke>/.specify/sdd/
├── config.json              ← role: spoke, hub_repo, feature, speckit
├── source.json              ← proveniência
├── gate.json                ← token recebido via PR
├── state.json               ← etapas concluídas localmente
└── pending-speckit.md       ← presente quando o spec-kit não está instalado
```

A proveniência nos spokes usa `hub_repo` (dono/nome do repositório Hub de origem). Isso é dado da spec, não um cadastro global.

## Controle de execução com dependências

Duas ordens são controladas separadamente:

1. **Dentro do spoke**: `/speckit.plan` → `/speckit.tasks` → `/speckit.implement` → `/speckit.converge`. A skill **não reimplementa** essas fases; só verifica o gate e registra a conclusão em `.specify/sdd/state.json`.
2. **Entre spokes**: vem de `specs/<feature>/dependency-graph.json`, com `depends_on` explícito — **não** deduzido do número da wave. O mesmo arquivo define `gate.required_state` e `gate.evidence`.

Estados: `pending → prepared → pr_created → spec_received → planned → tasked → implemented → converged`. `blocked`/`failed` são terminais.

O Hub é a autoridade: `manifest.json` guarda o estado de cada spoke. `@sdd-hub gate <feature> <spoke> --authorize` emite um token (`specs/<feature>/gates/<spoke>.json`) quando os predecessors fecham o gate; ele viaja no PR para `.specify/sdd/gate.json` do spoke. Antes de cada etapa, `scripts/check-gate.py` valida token + grafo local + etapa anterior, e só libera com `allowed: true`. Ativação de flag usa o mesmo script com `--activation`.

O Spoke nunca escreve no Hub: reporta estado por PR e o Hub atualiza o manifest com `--record-state`. Token é snapshot com timestamp — se um predecessor regredir, revoque e redistribua.

## Fluxo resumido

1. No Hub: `@sdd-hub setup` → `@sdd-hub specify <demanda>` → revisar e aprovar a Macro-Spec.
2. No Hub: `@sdd-hub delegate <feature>` → gera handoffs e o grafo de dependências (valida ciclos com `--validate-only`).
3. No Hub: `@sdd-hub distribute <feature>` → checa `spec_received`, prepara pacotes e abre um PR por spoke (com confirmação).
4. No Spoke: `@sdd-spoke intake <feature>` → cria/valida a spec local, copia grafo/token; se não houver spec-kit, registra pendência.
5. No Spoke: `@sdd-spoke run <feature> <step>` → checa o gate, delega ao `/speckit.*` correspondente e registra a etapa.
6. `@sdd-hub gate <feature> <spoke> --authorize` libera o downstream; repita até convergir. Comunique o status ao Hub por PR.

## Pré-requisitos

- OpenCode V2
- `git` para distribuição local
- `gh` (GitHub CLI) **opcional**: sem ele, o Hub gera pacote + URL de compare para abrir o PR manualmente
- `uv` para rodar `scripts/prepare-distribution.py`; nos spokes, `specify` para instalar o spec-kit quando necessário

## Segurança

- Nenhum `git push`, branch remota ou PR é criado sem confirmação explícita.
- O Hub nunca altera código de domínio nem faz push direto na branch padrão de um spoke.
- O Spoke nunca altera a Macro-Spec; gaps são corrigidos no Hub com regeneração dos handoffs.
