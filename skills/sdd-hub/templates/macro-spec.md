# Macro-Spec: {{FEATURE}} — {{TITULO}}

- **Status:** RASCUNHO
- **Hub:** `{{HUB_REPO}}`
- **Repositórios impactados:** {{REPOS_IMPACTADOS}}
- **Autor / Tech Lead:** {{AUTOR}}
- **Criada em:** {{DATA}}

---

## 1. Contexto e Objetivo de Negócio

### 1.1 Problema / Oportunidade

{{CONTEXTO}}

### 1.2 PRD (opcional)

- **Arquivo:** `{{PRD_PATH}}`
- **Resumo:** {{PRD_RESUMO}}

> O PRD é insumo de produto. Esta Macro-Spec é a fonte da verdade para delegação, contratos, waves e gates; em caso de divergência, prevalece esta spec (e o PRD deve ser atualizado no Hub).

### 1.3 Escopo e Não-Escopo

- **Inclui:** {{SCOPE_IN}}
- **Não inclui:** {{SCOPE_OUT}}

---

## 2. Contratos e Identificadores Compartilhados

- **Identificadores compartilhados:** {{SHARED_IDENTIFIERS}}
- **Campos compartilhados:** {{SHARED_FIELDS}}
- **Contrato formal:** `contracts/{{FEATURE}}/schema.yaml` (ou `N/A`, com justificativa)
- **Observações:** {{CONTRACT_NOTES}}

> Esta seção é copiada **integralmente** para todas as Spec-Deltas.

---

## 3. Matriz de Impacto por Repositório

| Repositório | Resumo da Alteração | Regra de gatilho (`trigger_id`) | Feature Flag? | Onda (Wave) | Justificativa |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `{{SPOKE_1}}` | {{ALTERACAO_1}} | `{{TRIGGER_ID_1}}` | Não | Wave 1 | {{JUSTIFICATIVA_1}} |
| `{{SPOKE_2}}` | {{ALTERACAO_2}} | `{{TRIGGER_ID_2}}` | Sim (`{{FLAG_2}}`) | Wave 2 | {{JUSTIFICATIVA_2}} |

> Inclua uma linha para **cada** capacidade impactada segundo `service-map.json`, mesmo sem integração direta. Capacidades avaliadas como sem impacto são registradas no checklist, não nesta tabela.

---

## 4. Requisitos Funcionais por Domínio

### 4.1 `{{SPOKE_1}}`

- **RF-{{SIGLA_1}}-01:** {{RF_1}}

### 4.2 `{{SPOKE_2}}`

- **RF-{{SIGLA_2}}-01:** {{RF_2}}

---

## 5. Ondas de Deploy (Waves)

> Quantas waves o domínio exigir. Repita o padrão abaixo; cada wave posterior só começa após o gate da anterior.

- **Wave 1:** {{WAVE1_SPOKES}}. Estratégia: {{ESTRATEGIA_WAVE1}}. Critério de saída: {{GATE_WAVE1}}.
- **Wave 2:** {{WAVE2_SPOKES}}. Estratégia: {{ESTRATEGIA_WAVE2}}. Bloqueada até conclusão formal da Wave 1.
- {{WAVES_EXTRA}}

---

## 6. Qualidade e Aprovação

- [ ] Todas as capacidades do service-map foram avaliadas (inclusive as sem impacto)
- [ ] Todo repositório impactado possui requisitos na Seção 4
- [ ] Todo `trigger_id` da Matriz existe em `service-map.json`
- [ ] Requisitos testáveis e com ID estável
- [ ] Waves, gates e flags definidos
- [ ] Critérios de aceite verificáveis
- [ ] Se houver PRD, os requisitos relevantes foram mapeados nesta Macro-Spec

**Aprovação:** RASCUNHO → EM_REVISAO → APROVADA (somente APROVADA habilita `delegate`).

---

## 7. Diagramas (opcional)

> Contexto visual de apoio. Os diagramas **não** substituem contratos, requisitos, waves nem dependências descritos em texto nesta spec.

- **Macro da tribo:** `{{DIAGRAMA_MACRO}}` (fonte: `service-map.json`; visão global dos componentes da tribo)
- **Desta feature:** {{DIAGRAMAS_FEATURE}}
- **Legenda:** {{DIAGRAMA_LEGENDA}}
- **Formatos aceitos:** `.drawio` (XML), `.drawio.svg`, `.svg`, `.png`, `.pdf`

{{DIAGRAMA_NOTAS}}

## Assumptions

- {{ASSUMPTIONS}}
