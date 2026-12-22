# Spec-Delta: {{FEATURE}} — {{SPOKE_ID}}

| Campo | Valor |
| :--- | :--- |
| **Repositório alvo** | `{{SPOKE_REPO}}` |
| **Macro-Spec de origem** | `{{HUB_REPO}}#{{FEATURE}}` |
| **Regras de gatilho** | {{TRIGGER_IDS}} |
| **Onda de deploy** | Wave {{WAVE}} |
| **Feature flag** | {{FEATURE_FLAG}} |
| **Dependências** | {{DEPENDENCIAS}} |
| **Emitida em** | {{DATA}} |

---

## 1. Contexto de Negócio

{{CONTEXTO_NEGOCIO}}

**PRD (opcional):** {{PRD_REF}}

## 2. Contratos e Identificadores Compartilhados

{{CONTRATOS}}

> Copiado integralmente da Macro-Spec. Não altere aqui.

## 3. Escopo Técnico deste Serviço

{{ESCOPO_TECNICO}}

## 4. Critérios de Aceite

{{CRITERIOS_ACEITE}}

## 5. Instrução Local

1. Execute `/speckit.plan`, depois `/speckit.tasks` e `/speckit.implement`, **um de cada vez**, revisando cada resultado.
2. Se o spec-kit não estiver instalado, use `@sdd-spoke intake {{FEATURE}}` para criar a estrutura SDD e registrar a pendência.
3. Cite `Refs: {{HUB_REPO}}#{{FEATURE}}` no PR de implementação.
4. A liberação da Wave {{WAVE}} depende de: {{GATE}}.

## 6. Fora de Escopo

{{FORA_DE_ESCOPO}}

---

## 7. Diagramas (opcional)

> Copiado da Macro-Spec. Se o pacote de distribuição trouxer arquivos, eles estarão em `diagrams/macro/` (tribo) e `diagrams/feature/` (feature) dentro do pacote.

- **Macro da tribo:** `{{DIAGRAMA_MACRO}}`
- **Desta feature:** {{DIAGRAMAS_FEATURE}}
- **Legenda:** {{DIAGRAMA_LEGENDA}}

Os diagramas são contexto de apoio; contratos, requisitos e dependências continuam válidos apenas no texto desta Spec-Delta.
