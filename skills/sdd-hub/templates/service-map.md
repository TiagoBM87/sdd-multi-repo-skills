# Mapa de Capacidades e Repositórios: {{TRIBO}}

> **Fonte da verdade:** `.specify/memory/service-map.json`. Este arquivo é a visão legível para humanos; mantenha-os sincronizados. Os placeholders e exemplos aqui descrevem apenas a **forma**, não um domínio específico.

> **Regra de Consulta Obrigatória:** ao elaborar ou revisar qualquer `spec.md`, avalie **todas** as capacidades abaixo contra os requisitos funcionais da demanda. A ausência de integração síncrona ou assíncrona entre dois serviços **não** elimina impacto de negócio.

## Catálogo de Capacidades

| Domínio / Capacidade | Repositório | Responsabilidades Principais | IDs de Gatilho |
| :--- | :--- | :--- | :--- |
| {{CAPACIDADE_1}} | `{{REPO_1}}` | {{RESPONSABILIDADES_1}} | `{{TRIGGER_ID_1}}` |
| {{CAPACIDADE_2}} | `{{REPO_2}}` | {{RESPONSABILIDADES_2}} | `{{TRIGGER_ID_2}}` |
| {{CAPACIDADE_3}} | `{{REPO_3}}` | {{RESPONSABILIDADES_3}} | `{{TRIGGER_ID_3}}` |

## Regras de Gatilho

Cada regra possui um `id`, termos de casamento (`match`) e a lista de `spoke_ids` impactados no JSON. Descreva os gatilhos com o vocabulário real do seu domínio.

| ID | Termos / sinônimos | Repositórios impactados | Justificativa |
| :--- | :--- | :--- | :--- |
| `{{TRIGGER_ID_1}}` | {{TERMOS_1}} | {{SPOKES_1}} | {{JUSTIFICATIVA_1}} |
| `{{TRIGGER_ID_2}}` | {{TERMOS_2}} | {{SPOKES_2}} | {{JUSTIFICATIVA_2}} |

## Diagrama macro da tribo (opcional)

> Visão geral de todos os componentes envolvidos na tribo. É contexto de apoio: `service-map.json` continua sendo a fonte da verdade para gatilhos e mapeamento domínio → repositório.

- **Arquivo:** `.specify/memory/diagrams/tribo.drawio`
- **Título:** {{DIAGRAMA_TITULO}}
- **Legenda:** {{DIAGRAMA_LEGENDA}}
- **Formatos aceitos:** `.drawio` (XML), `.drawio.svg`, `.svg`, `.png`, `.pdf`

{{DIAGRAMA_NOTAS}}

## Pendências do mapa

- {{LACUNAS_CONHECIDAS}}
