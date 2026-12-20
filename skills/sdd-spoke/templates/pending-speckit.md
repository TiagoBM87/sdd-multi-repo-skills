# Pendência: instalação do Spec Kit

Este repositório recebeu a Spec-Delta `{{FEATURE}}` do Hub `{{HUB_REPO}}`, mas **o spec-kit ainda não está instalado**.

A spec foi criada na estrutura SDD (`specs/<feature>/spec.md`, `checklists/`, `.specify/memory/constitution.md`) e pode ser revisada agora. A execução de `/speckit.plan`, `/speckit.tasks` e `/speckit.implement` está **bloqueada** até a instalação.

## Instalação

Pré-requisitos: Python 3.11+, `uv` e OpenCode.

```powershell
# Projeto existente (recomendado neste caso)
uv tool install specify-cli
specify init . --integration opencode

# Se o projeto já tiver parte da estrutura .specify/
specify integration install opencode
```

## Após instalar

1. Atualize `.specify/sdd/config.json`: `"speckit": "installed"`.
2. Remova este arquivo ou marque-o como resolvido.
3. Rode `@sdd-spoke run {{FEATURE}}`.
4. Cite `Refs: {{HUB_REPO}}#{{FEATURE}}` no PR de implementação.
