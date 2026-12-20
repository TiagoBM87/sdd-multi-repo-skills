# Constitution — {{TRIBO}}

> Princípios que governam todas as fases do SDD neste Hub. Ajuste antes de usar.

## 1. Especificação antes de código

Nenhuma implementação começa sem spec, plano e tarefas aprovados. A spec descreve **o quê** e **por quê**; decisões técnicas ficam no plano.

## 2. Impacto transversal

Toda demanda é avaliada contra o `service-map.json`. Ausência de integração direta entre capacidades não elimina impacto de negócio.

## 3. Contratos compartilhados

Identificadores e campos comuns são definidos uma única vez na Macro-Spec e replicados integralmente nas Spec-Deltas.

## 4. Deploy em ondas

Mudanças que podem afetar consumidores são publicadas em ondas. Uma onda posterior só é ativada após o gate da anterior; feature flags são usadas quando aplicável.

## 5. Qualidade

Requisitos testáveis, critérios mensuráveis, rastreabilidade entre requisito → tarefa → teste. PRs de implementação citam a origem `Refs: <hub_repo>#<feature>`.

## 6. Idioma e documentação

Artefatos SDD em pt-BR. Termos técnicos e identificadores de código permanecem no idioma original do sistema.

## 7. Governança de mudança

Alterações em uma Macro-Spec já delegada exigem regeneração das Spec-Deltas e novos PRs. Nunca edite apenas o handoff.
