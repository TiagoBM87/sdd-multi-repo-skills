# Distribuição de Spec-Deltas via PR

## Princípios

- Cada spoke recebe **um** PR com **uma** Spec-Delta.
- O Hub nunca faz push direto para a branch padrão do spoke.
- Todo PR é originado da branch `sdd/<feature>/<spoke-id>`.
- Nenhuma ação remota sem confirmação do usuário. `gh` não é obrigatório, mas simplifica a abertura do PR.
- O conteúdo do handoff vai para `specs/<feature>/spec.md` no spoke — é a spec canônica dele.
- Antes de preparar, `check-gate.py --step spec_received` decide se o spoke pode receber a spec. O grafo e o token viajam no PR para que o Spoke também possa verificar dependências localmente.

## Preparação (sem rede, sem push)

```powershell
uv run "<skills-root>/sdd-hub/scripts/prepare-distribution.py" `
  --hub-root "<abs>" --feature "<feature>" --spoke "<spoke-id>" `
  --skill-root "<skills-root>/sdd-hub" `
  [--speckit-pending]
```

Saída: `specs/<feature>/distribution/<spoke-id>/`

| Arquivo | Finalidade |
| --- | --- |
| `spec.md` | Cópia integral do handoff. |
| `source.json` | Proveniência: `hub_repo`, `feature`, `spoke_id`, `wave`, `feature_flag`, `generated_at`, `prd` (quando houver) e `diagrams`. |
| `dependency-graph.json` | Cópia do grafo com `depends_on`/gates; o Spoke valida o token contra ele. |
| `gate.json` | Token emitido por `@sdd-hub gate ... --authorize`. Ausente = dependências ainda não fechadas; o `run` bloqueia. |
| `pending-speckit.md` | Presente quando o spoke ainda não tem spec-kit; registrado como pendência. |
| `prd.*` | Opcional: PRD da feature, copiado de `specs/<feature>/prd.*` (somente contexto). |
| `diagrams/macro/` | Opcional: diagrama macro da tribo, copiado de `.specify/memory/diagrams/`. |
| `diagrams/feature/` | Opcional: diagramas da feature, copiados de `specs/<feature>/diagrams/`. |
| `PR-BODY.md` | Corpo pronto do PR, com checklist e `Refs: <hub_repo>#<feature>`. |
| `plan.json` | Branch, base, lista de arquivos e comandos sugeridos. |

O script também atualiza `.specify/sdd/manifest.json`: `status: "prepared"`, `prepared_at`, `payload`.

Use `--speckit-pending` quando o mapa/registro indicar que o spoke ainda não instalou o spec-kit.

## Execução com `local_path` válido

Requer: diretório existe, é um repositório git, working tree limpo (`git status --porcelain` vazio).

```powershell
$spoke = "<caminho local do spoke>"
$branch = "sdd/<feature>/<spoke-id>"
$payload = "<hub>/specs/<feature>/distribution/<spoke-id>"

git -C $spoke switch -C $branch
New-Item -ItemType Directory -Force "$spoke/specs/<feature>" | Out-Null
Copy-Item "$payload/spec.md" "$spoke/specs/<feature>/spec.md" -Force
New-Item -ItemType Directory -Force "$spoke/.specify/sdd" | Out-Null
Copy-Item "$payload/source.json" "$spoke/.specify/sdd/source.json" -Force
if (Test-Path "$payload/dependency-graph.json") {
  Copy-Item "$payload/dependency-graph.json" "$spoke/specs/<feature>/dependency-graph.json" -Force
}
if (Test-Path "$payload/gate.json") {
  Copy-Item "$payload/gate.json" "$spoke/.specify/sdd/gate.json" -Force
}
if (Test-Path "$payload/pending-speckit.md") {
  Copy-Item "$payload/pending-speckit.md" "$spoke/.specify/sdd/pending-speckit.md" -Force
}
Get-ChildItem -Path "$payload/prd.*" -ErrorAction SilentlyContinue | ForEach-Object {
  Copy-Item $_.FullName "$spoke/specs/<feature>/$($_.Name)" -Force
}
if (Test-Path "$payload/diagrams/macro") {
  Copy-Item "$payload/diagrams/macro" "$spoke/.specify/memory/diagrams" -Recurse -Force
}
if (Test-Path "$payload/diagrams/feature") {
  Copy-Item "$payload/diagrams/feature" "$spoke/specs/<feature>/diagrams" -Recurse -Force
}
git -C $spoke add specs/<feature> .specify/sdd
if (Test-Path "$spoke/.specify/memory/diagrams") {
  git -C $spoke add .specify/memory/diagrams
}
git -C $spoke commit -m "docs(sdd): recebe spec-delegada <feature> de <hub_repo>"
git -C $spoke push -u origin $branch
```

Abra o PR:

```powershell
gh pr create --repo <owner>/<spoke> --base main --head $branch `
  --title "SDD <feature>: Spec-Delta para <spoke-id>" `
  --body-file "$payload/PR-BODY.md"
```

Sem `gh`, abra no navegador a URL de compare pré-preenchida:

```
https://github.com/<owner>/<spoke>/compare/main...sdd/<feature>/<spoke-id>?expand=1
```

e cole o conteúdo de `PR-BODY.md`.

## Execução sem `local_path`

1. Se `gh` estiver disponível: `gh repo clone <owner>/<spoke> <temp>` (ou use a API do GitHub para criar blob/tree/commit/ref) e siga o fluxo acima no clone temporário.
2. Sem `gh`: mantenha `status: "pending_manual"` no manifest. Entregue o pacote em `distribution/<spoke-id>/` e os comandos de `plan.json` para o usuário executar. **Não** marque `pr_created` sem URL confirmada.

## Atualização do manifest

Após cada tentativa, atualize a entrada do spoke:

- `status`: `pending` → `prepared` → `pr_created` → `spec_received` → `planned` → `tasked` → `implemented` → `converged` (ou `pending_manual` | `blocked` | `failed`)
- `pr_url`: URL retornada pelo `gh` ou pela web
- `gate_evidence`: evidência do gate do predecessor (PR merge, smoke)
- `gate_authorized` / `gate_authorized_at`: preenchidos quando o Hub emite o token

Use `check-gate.py --record-state <estado> [--evidence <url>]` para gravar o status; não edite o manifest na mão.

## Ciclo de gate entre Hub e Spoke

1. O predecessor avança no spoke; o estado é reportado por PR e o Hub atualiza o manifest com `--record-state`, anexando `gate_evidence`.
2. `@sdd-hub gate <feature> <downstream> [--activation]` verifica `depends_on` contra o manifest. Se liberado, `--authorize` grava `specs/<feature>/gates/<downstream>.json`.
3. O token vai no pacote de distribuição (ou em um PR de atualização) para `.specify/sdd/gate.json` do spoke.
4. `sdd-spoke run` valida o token + o grafo local antes de cada `/speckit.*` e registra a etapa em `.specify/sdd/state.json`.
5. Se o predecessor regredir, revogue o token no Hub e redistribua — ele é um snapshot com data, não uma consulta remota.
- `updated_at`: ISO-8601

## Checklist antes de qualquer push

- [ ] Macro-Spec está `APROVADA`
- [ ] Handoff contém apenas o escopo daquele spoke
- [ ] Contratos compartilhados (§2) estão integrais em todas as Spec-Deltas
- [ ] Wave e feature flag conferem com o `dependency-graph.md`
- [ ] Se existir PRD, foi copiado para `prd.*` no pacote
- [ ] Se existirem diagramas, foram copiados para `diagrams/macro/` e/ou `diagrams/feature/` no pacote
- [ ] Usuário confirmou o envio
- [ ] Working tree do spoke está limpa
- [ ] Branch remota `sdd/<feature>/<spoke-id>` não existe ainda (ou usuário autorizou reenvio)
