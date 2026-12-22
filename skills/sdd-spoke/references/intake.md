# Intake e execução no Spoke

## Detecção do spec-kit

Considere instalado se **qualquer** destes existir:

- `.opencode/commands/speckit.*.md`
- `.claude/commands/speckit-*.md`
- `.specify/scripts/` com `check-prerequisites.*` ou `resolve-template.*`
- `.specify/init-options.json`

Se nada existir, trate como **não instalado**.

## Origem da spec

Ordem de preferência:

1. `specs/<feature>/spec.md` já presente (veio no PR).
2. `.specify/sdd/source.json` com `hub_repo` e `feature` — use para validar proveniência.
3. `specs/<feature>/distribution/<spoke-id>/spec.md` de um pacote do Hub — copie para `specs/<feature>/spec.md`.

Nunca reescreva o conteúdo da spec-delegada. Se algo estiver incompleto, reporte ao Hub; não corrija localmente.

Junto com a spec, o pacote do Hub traz `dependency-graph.json` (para `specs/<feature>/`) e, quando autorizado, `gate.json` (para `.specify/sdd/`). Copie os dois: sem eles, `run` bloqueia com `token de gate ausente`. O estado local vai em `.specify/sdd/state.json`, gravado por `check-gate.py --record`.

## PRD opcional

Se o pacote trouxer `prd.*`, copie-o para `specs/<feature>/prd.*` no Spoke. O PRD é insumo de produto e contexto somente leitura: a `spec.md` delegada continua sendo a fonte da verdade para requisitos, contratos, waves e gates. Se o PRD divergir da spec, siga a spec e reporte a divergência ao Hub.

## Diagramas opcionais

O pacote pode trazer diagramas em dois níveis. Copie o que existir:

| Pacote do Hub | Destino no Spoke | Conteúdo |
| :--- | :--- | :--- |
| `diagrams/macro/` | `.specify/memory/diagrams/` | Diagrama macro da tribo (todos os componentes envolvidos). |
| `diagrams/feature/` | `specs/<feature>/diagrams/` | Diagramas específicos da feature. |

Formatos aceitos: `.drawio` (XML nativo), `.drawio.svg`, `.svg`, `.png`, `.pdf`. Preencha a seção `Diagramas (opcional)` da `specs/<feature>/spec.md` com os caminhos presentes (ou `N/A`). Diagramas são contexto de apoio: contratos, requisitos e dependências continuam válidos apenas no texto da spec; divergência é reportada ao Hub, nunca corrigida localmente.

## Com spec-kit instalado

1. Confira se `.specify/memory/constitution.md` existe. Se não, crie a partir de `templates/constitution.md` e marque como stub.
2. Escreva `.specify/sdd/config.json`:

```json
{
  "role": "spoke",
  "spoke_id": "ms-exemplo",
  "hub_repo": "owner/tribe-specs",
  "feature": "042-novo-produto",
  "wave": 1,
  "feature_flag": null,
  "speckit": "installed",
  "updated_at": "ISO-8601"
}
```

3. Delegue ao spec-kit local, **um comando por vez**, revisando cada resultado:
   - `/speckit.plan` com as decis técnicas do serviço;
   - `/speckit.tasks`;
   - `/speckit.implement` (por fases, se a feature for grande).
4. Não duplique as instruções desses comandos: eles são a fonte da verdade quando instalados.

## Sem spec-kit instalado

1. Crie `specs/<feature>/spec.md` a partir de `templates/spec.md`, inserindo o handoff integralmente no corpo.
2. Crie `.specify/memory/constitution.md` a partir de `templates/constitution.md` se não existir.
3. Crie `specs/<feature>/checklists/requirements.md` com os itens essenciais de qualidade da spec.
4. Copie `templates/pending-speckit.md` para `.specify/sdd/pending-speckit.md`, preenchendo o comando de instalação adequado:
   - projeto novo: `specify init <nome> --integration opencode`
   - projeto existente: `specify init . --integration opencode` **ou** `specify integration install opencode` se já houver estrutura `.specify/`.
5. Escreva `.specify/sdd/config.json` com `speckit: "pending"`.
6. **Pare aqui**: não rode `specify init` automaticamente e não implemente código sem autorização explícita. A origem `hub_repo` já está registrada no `.specify/sdd/config.json` e no `source.json`; não existe cadastro global de spokes.

## Atualização no Hub

Após concluir a Wave 1 (ou a feature inteira), informe ao usuário para registrar o status no Hub. O Hub atualiza o `manifest.json`; o spoke nunca escreve no repositório do Hub diretamente.

## Proveniência

`.specify/sdd/source.json` deve conter no mínimo:

```json
{
  "hub_repo": "owner/tribe-specs",
  "feature": "042-novo-produto",
  "spoke_id": "ms-exemplo",
  "wave": 1,
  "feature_flag": null,
  "generated_at": "ISO-8601"
}
```
