# Protocolo SDD Hub-and-Spoke

## Papéis

- **Hub**: repositório de governança. Guarda `service-map.json` (fonte da verdade), `service-map.md` (visão legível), a Macro-Spec aprovada, os handoffs e o grafo de dependências. Não implementa features de domínio.
- **Spoke**: repositório de um serviço. Recebe uma Spec-Delta e executa `plan → tasks → implement` localmente, com o spec-kit instalado ou não.

Vários hubs podem coexistir, cada um com seu próprio `.specify/` e `specs/`. Não há cadastro global: um repositório é Hub porque seu `.specify/sdd/config.json` diz `role: hub`, criado por `@sdd-hub setup`. Nunca misture features de hubs diferentes em um mesmo `specs/`.

## Nomenclatura

- Feature: `NNN-short-name` — `NNN` é o próximo número livre em `specs/`, `short-name` tem 2–4 palavras em kebab-case.
- Branch de distribuição: `sdd/<feature>/<spoke-id>`.
- Handoff: `specs/<feature>/handoffs/<spoke-id>.md`.
- Requisito: `RF-<SIGLA>-NN`, onde a SIGLA é definida pelo time no vocabulário do Hub.
- Flag: padrão de nome definido pelo time no Hub (ex.: `ff-<acao>-<recurso>`); consistente em Matriz, handoff e grafo.

## PRD opcional

O PRD (Product Requirements Document) é **insumo de produto**, não fonte autoritativa da execução. A Macro-Spec aprovada é a fonte da verdade para delegação, contratos, waves, gates e requisitos rastreáveis.

- Quando o usuário fornecer um PRD (por exemplo via `@sdd-hub specify ... --prd <arquivo>`), copie-o para `specs/<feature>/prd.*` no Hub e referencie-o na Macro-Spec (§1.2) e em cada Spec-Delta (§1).
- Extraia do PRD problema, objetivo, escopo/não-escopo, personas, requisitos e critérios de aceite; reflicta o que for relevante na Macro-Spec com IDs `RF-<SIGLA>-NN`. Não copie o PRD inteiro como requisito se ele contiver detalhes de implementação.
- Se o PRD divergir da Macro-Spec, **prevalece a Macro-Spec** e a divergência é reportada ao Hub para correção no PRD. Nunca corrija a spec no Spoke.
- `prepare-distribution.py` inclui `prd.*` no pacote quando existir; `source.json` registra o nome em `prd` e `plan.json` inclui `specs/<feature>/prd.*` nos arquivos/comandos de cópia.
- `intake` (Spoke) copia o PRD para `specs/<feature>/prd.*` como contexto somente leitura. Não é obrigatório e não gera gate próprio.

## Diagramas opcionais (draw.io)

Diagramas são **contexto de apoio**, nunca fonte autoritativa. Contratos, requisitos, waves e `depends_on` continuam válidos apenas no texto da Macro-Spec, do handoff e do `dependency-graph.json`.

Há dois níveis:

| Nível | Local no Hub | Referência | Finalidade |
| :--- | :--- | :--- | :--- |
| **Macro da tribo** | `.specify/memory/diagrams/` | `service-map.json` → `diagram` (e visão legível em `service-map.md`) | Mapear **todos** os componentes envolvidos na tribo, independente de uma feature específica. |
| **Por feature** | `specs/<feature>/diagrams/` | Seção `Diagramas (opcional)` da Macro-Spec e do handoff | Mostrar a visão daquela demanda (componentes tocados, fluxo, fronteiras). |

Formatos aceitos: `.drawio` (XML nativo), `.drawio.svg`, `.svg`, `.png`, `.pdf`. O `.drawio` é o original editável; os demais são exportações para leitura rápida.

Regras de uso:

1. `setup` cria `.specify/memory/diagrams/` e preenche `diagram` no `service-map.json` quando o usuário fornecer o arquivo macro; se não houver, o campo fica ausente e nada é obrigatório.
2. `specify` lê o diagrama macro como contexto e preenche a Seção 7 da Macro-Spec; se o usuário fornecer diagramas da feature, copie-os para `specs/<feature>/diagrams/`.
3. `delegate` replica as referências de diagramas para cada Spec-Delta. O `prepare-distribution.py` copia os arquivos para `diagrams/macro/` e `diagrams/feature/` no pacote.
4. `intake` (Spoke) copia `diagrams/macro/` para `.specify/memory/diagrams/` e `diagrams/feature/` para `specs/<feature>/diagrams/`, preenchendo a seção `Diagramas (opcional)` da spec local.
5. Ao ler um diagrama, extraia rótulos, conexões e agrupamentos. Se o diagrama contradisser o texto da spec, **prevalece o texto** e a divergência é reportada ao Hub — nunca corrija a spec localmente.

## Máquina de estados da Macro-Spec

```
RASCUNHO  →  EM_REVISAO  →  APROVADA  →  (delegada)
    ↑            |
    └────────────┘  se a revisão apontar gaps
```

- `specify` cria em `RASCUNHO`.
- O usuário (Tech Lead) promove para `EM_REVISAO` e depois `APROVADA`.
- `delegate` **bloqueia** se `Status != APROVADA`.
- Alterar uma Macro-Spec já delegada exige: corrigir a spec, regenerar handoffs e reenviar PRs (não editar só o handoff).

## Detecção de impacto (obrigatória)

A fonte da verdade é `.specify/memory/service-map.json`; o `.md` é apenas a visão legível. **As regras e capacidades são definidas pelo time para o domínio daquele Hub**: a skill não possui vocabulário de domínio pré-definido e não deve inferir serviços a partir de exemplos de template.

Algoritmo:

1. Extraia da descrição e dos requisitos os fatos e termos relevantes, incluindo sinônimos e variações de idioma usadas pelo time.
2. Para cada `trigger_rules[]`, compare os termos de `match` com esses fatos. O `id` da regra é o rótulo rastreável do gatilho.
3. A união dos `spoke_ids` das regras que casaram forma os **candidatos a impactados**.
4. Para cada candidato, resolva `capabilities[]` para obter `repo` e `responsibilities` e escreva uma linha na Matriz de Impacto com: `trigger_id`, resumo da alteração, feature flag (ou `Não`), wave e justificativa.
5. Mesmo as capabilities que **não** casaram devem ser avaliadas explicitamente; registre o resultado no checklist como `avaliado sem impacto`. Ausência de integração síncrona ou assíncrona nunca é critério para eliminar impacto.
6. Se nenhuma regra casar, ou se a demanda citar um domínio ausente do mapa, grave `[LACUNA NO MAPA: ...]`, pergunte ao usuário e **não invente repositórios**.
7. Consistência obrigatória: todo `spoke_ids` de uma regra existe em `capabilities`; todo `repo` de `capabilities` existe em `config.spokes` com o mesmo valor. Divergência é erro.

A Matriz de Impacto da Macro-Spec é o **único** insumo usado por `delegate` — ele não reinterpreta as regras.

## Ondas de deploy (Waves)

- O número de waves é definido pelo domínio: pode ser 1, 2 ou N.
- **Primeira wave**: mudanças publicáveis sem quebrar consumidores, habitualmente em *dark launch*. Critério de saída definido na própria spec.
- **Waves seguintes**: só começam após o gate formal da wave anterior. Rollout gradual com feature flag quando aplicável.
- Uma wave posterior nunca pode liberar comportamento antes do gate da anterior.
- Toda flag usada em uma wave deve aparecer na Matriz de Impacto, no handoff e no `dependency-graph.md`.

## Controle de execução e gates

- **Dentro do spoke**, a ordem `plan → tasks → implement → converge` é do spec-kit oficial. A skill apenas verifica o gate e registra a conclusão em `.specify/sdd/state.json`.
- **Entre spokes**, a ordem vem de `specs/<feature>/dependency-graph.json`, com `depends_on` **explícito**. Número de wave é informação, não regra: dependências na mesma wave ou entre waves não consecutivas são permitidas e devem ser declaradas.
- Estados, em ordem: `pending → prepared → pr_created → spec_received → planned → tasked → implemented → converged`. `blocked` e `failed` são terminais e sempre bloqueiam.

Máquina de dois lados:

| Lado | Fonte autoritativa | Escrita |
| :--- | :--- | :--- |
| Hub | `dependency-graph.json` + `.specify/sdd/manifest.json` | `check-gate.py --record-state`, `--authorize` |
| Spoke | `specs/<feature>/dependency-graph.json` + `.specify/sdd/gate.json` + `.specify/sdd/state.json` | `check-gate.py --record` |

- O **Hub** é a autoridade das dependências. Quando os predecessors fecham o gate, `@sdd-hub gate ... --authorize` emite um token em `specs/<feature>/gates/<spoke>.json` com snapshot dos estados e evidências. O token viaja ao Spoke via PR (`prepare-distribution.py` já o inclui no pacote).
- O **Spoke** nunca escreve no repositório do Hub. Reporta conclusão por PR/comentário; o Hub atualiza o manifest. Sem token válido, `run` bloqueia.
- Antes de **qualquer** `/speckit.*` e antes de ativar feature flag, rode `scripts/check-gate.py` e exija `allowed: true`. Se `allowed: false`, mostre os `blockers` e pare.
- Token é snapshot com timestamp: se um predecessor regredir ou o PR for reaberto, revoque e redistribua.
- Valide o grafo com `--validate-only` no `delegate`: ids duplicados, `depends_on` desconhecido e ciclos são erro.

## Checklist de qualidade da Macro-Spec

Crie `specs/<feature>/checklists/requirements.md` e marque cada item após validar:

- [ ] Contexto de negócio e não-escopo explícitos
- [ ] Identificadores e contratos compartilhados definidos (ou justificadamente ausentes)
- [ ] Todas as capacidades do `service-map.json` avaliadas (inclusive as sem impacto)
- [ ] Nenhum serviço impactado sem requisito correspondente
- [ ] Requisitos testáveis e com ID estável (`RF-...`)
- [ ] Waves e gates definidos; flags nomeadas
- [ ] Critérios de aceite verificáveis sem detalhes de implementação
- [ ] Status e autor registrados
- [ ] Sem termos como "TBD" ou "a definir" sem `[NEEDS CLARIFICATION]`

Clarificações: no máximo **3** marcadores `[NEEDS CLARIFICATION: ...]`, priorizados por escopo > segurança/privacidade > UX > detalhes técnicos. Faça suposições razoáveis para o resto e registre em `Assumptions`.

## Limites de atuação

- O Hub não escreve código de serviço, não roda `plan/tasks/implement` de domínio e não altera repositórios spokes sem PR.
- Spokes não alteram a Macro-Spec nem o manifest do Hub; corrigem gaps no Hub e reportam estado por PR.
- Nada é pushado ou PR aberto sem confirmação explícita do usuário.

## Resolução multi-hub

1. O Hub é sempre o repositório atual, identificado por `.specify/sdd/config.json` com `role: hub`.
2. Se o usuário citar outro Hub, pergunte o caminho absoluto ou o repositório dele; não existe índice global para consultar.
3. Nunca assuma "o primeiro hub" nem misture features de Hubs distintos no mesmo `specs/`.
4. Para criar um novo Hub, rode `@sdd-hub setup` no repositório desejado — cada um passa a se autodeclarar Hub localmente.
