# Grafo de Dependências: {{FEATURE}}

**Hub de origem:** `{{HUB_REPO}}`
**Gerado em:** {{DATA}}

> **Fonte da verdade:** `dependency-graph.json`. Este arquivo é a visão legível; mantenha-os sincronizados. `depends_on` é explícito e não é deduzido da numeração da wave.

## Ordem das Waves

> Quantas waves forem necessárias ao domínio. Repita as linhas abaixo para a Wave 3, 4, etc.

| Wave | Capacidades / Spokes | Estratégia | Gate de saída |
| :--- | :--- | :--- | :--- |
{{LINHAS_WAVES}}

## Regras de bloqueio

1. Uma wave posterior só inicia após conclusão formal da wave anterior.
2. Nenhuma feature flag de uma wave posterior pode ser ativada antes do gate da wave anterior.
3. {{REGRAS_EXTRA}}

## Resumo para automação

```yaml
feature: {{FEATURE}}
hub_repo: {{HUB_REPO}}
waves:
{{RESUMO_WAVES_YAML}}
```
