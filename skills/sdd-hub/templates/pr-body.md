## SDD: Spec-Delta `{{FEATURE}}` → `{{SPOKE_ID}}`

Esta PR entrega a spec delegada pelo Hub `{{HUB_REPO}}` ao repositório `{{SPOKE_REPO}}`.

- **Macro-Spec:** `{{HUB_REPO}}#{{FEATURE}}`
- **Wave:** {{WAVE}}
- **Feature flag:** {{FEATURE_FLAG}}
- **Arquivo principal:** `specs/{{FEATURE}}/spec.md`
- **Origem:** `{{HUB_REPO}}#{{FEATURE}}`

### Checklist de recebimento

- [ ] A spec chegou integralmente (contratos compartilhados preservados)
- [ ] O escopo corresponde apenas a este serviço
- [ ] A constitution local foi consultada
- [ ] spec-kit instalado **ou** pendência registrada em `.specify/sdd/pending-speckit.md`

### Execução local

1. `@sdd-spoke intake {{FEATURE}}`
2. `@sdd-spoke run {{FEATURE}}` (somente após o spec-kit estar instalado)

Refs: {{HUB_REPO}}#{{FEATURE}}
