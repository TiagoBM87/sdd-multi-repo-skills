#!/usr/bin/env bash
# Instala as skills SDD Multi-Repo para uma ou mais ferramentas de IA.
# Uso: ./install.sh --agent all
#      ./install.sh --agent agents,codex --scope user
#      ./install.sh --agent all --scope project --project-root /repo/do/time
set -euo pipefail

AGENTS="opencode"
SCOPE="user"
HOME_DIR="$HOME"
PROJECT_ROOT="$PWD"
SOURCE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/skills"
CHANNEL="windsurf"
FORCE=0
LINK=0

usage() {
  cat <<'EOF'
Uso: install.sh [opcoes]

  --agent LISTA     opencode,claude,agents,codex,copilot,devin,windsurf,kiro,all (padrao: opencode)
  --scope user|project   padrao: user
  --home DIR        diretorio home (padrao: $HOME)
  --project-root DIR     raiz do projeto (padrao: diretorio atual)
  --source DIR      diretorio com as skills (padrao: ./skills)
  --channel NOME    canal Windsurf: windsurf|windsurf-next|windsurf-insiders
  --force           substitui diretorios existentes das tres skills
  --link            cria symlinks em vez de copiar
  --help            mostra esta ajuda
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --agent) AGENTS="$2"; shift 2 ;;
    --scope) SCOPE="$2"; shift 2 ;;
    --home) HOME_DIR="$2"; shift 2 ;;
    --project-root) PROJECT_ROOT="$2"; shift 2 ;;
    --source) SOURCE_DIR="$2"; shift 2 ;;
    --channel) CHANNEL="$2"; shift 2 ;;
    --force) FORCE=1; shift ;;
    --link) LINK=1; shift ;;
    --help|-h) usage; exit 0 ;;
    *) echo "Opcao desconhecida: $1" >&2; usage; exit 2 ;;
  esac
done

SKILLS=(sdd sdd-hub sdd-spoke)
VALID=" opencode claude agents codex copilot devin windsurf kiro all "

if [[ "$AGENTS" == "all" ]]; then
  SELECTED=(opencode claude agents codex copilot devin kiro)
else
  IFS=',' read -r -a SELECTED <<< "$AGENTS"
fi

for s in "${SKILLS[@]}"; do
  if [[ ! -f "$SOURCE_DIR/$s/SKILL.md" ]]; then
    echo "Skill '$s' ausente em $SOURCE_DIR. Use o repositorio completo." >&2
    exit 1
  fi
done

target_for() {
  local agent="$1"
  if [[ "$SCOPE" == "project" ]]; then
    case "$agent" in
      opencode) echo "" ;;
      claude)   echo "$PROJECT_ROOT/.claude/skills" ;;
      agents)   echo "$PROJECT_ROOT/.agents/skills" ;;
      codex)    echo "$PROJECT_ROOT/.codex/skills" ;;
      copilot)  echo "$PROJECT_ROOT/.github/skills" ;;
      devin)    echo "$PROJECT_ROOT/.devin/skills" ;;
      windsurf) echo "$PROJECT_ROOT/.windsurf/skills" ;;
      kiro)     echo "$PROJECT_ROOT/.kiro/skills" ;;
    esac
  else
    case "$agent" in
      opencode) echo "$HOME_DIR/.config/opencode/skills" ;;
      claude)   echo "$HOME_DIR/.claude/skills" ;;
      agents)   echo "$HOME_DIR/.agents/skills" ;;
      codex)    echo "$HOME_DIR/.codex/skills" ;;
      copilot)  echo "$HOME_DIR/.copilot/skills" ;;
      devin)    echo "$HOME_DIR/.config/devin/skills" ;;
      windsurf) echo "$HOME_DIR/.codeium/$CHANNEL/skills" ;;
      kiro)     echo "$HOME_DIR/.kiro/skills" ;;
    esac
  fi
}

prefix_for() {
  case "$1" in
    opencode) echo '@' ;;
    codex) echo '$' ;;
    *) echo '/' ;;
  esac
}

for agent in "${SELECTED[@]}"; do
  if [[ "$VALID" != *" $agent "* ]]; then
    echo "Agente invalido: $agent" >&2
    exit 2
  fi
  target="$(target_for "$agent")"
  if [[ -z "$target" ]]; then
    echo "[${agent}] ignorado: nao suporta escopo de projeto"
    continue
  fi
  mkdir -p "$target"
  echo "[${agent}] -> $target"
  for s in "${SKILLS[@]}"; do
    dest="$target/$s"
    if [[ -e "$dest" || -L "$dest" ]]; then
      if [[ "$LINK" -eq 1 ]]; then
        if [[ "$FORCE" -eq 0 ]]; then
          echo "  $dest existe; use --force com --link para substituir" >&2
          continue
        fi
        rm -rf "$dest"
        ln -s "$SOURCE_DIR/$s" "$dest"
      elif [[ "$FORCE" -eq 1 ]]; then
        rm -rf "$dest"
        mkdir -p "$dest"
        cp -R "$SOURCE_DIR/$s/." "$dest/"
      else
        mkdir -p "$dest"
        cp -R "$SOURCE_DIR/$s/." "$dest/"
      fi
    else
      if [[ "$LINK" -eq 1 ]]; then
        ln -s "$SOURCE_DIR/$s" "$dest"
      else
        mkdir -p "$dest"
        cp -R "$SOURCE_DIR/$s/." "$dest/"
      fi
    fi
    if [[ ! -f "$dest/SKILL.md" ]]; then
      echo "Falha na validacao: $dest/SKILL.md nao existe" >&2
      exit 1
    fi
  done
done

echo ""
echo "Instalacao concluida. Prefixos:"
for agent in "${SELECTED[@]}"; do
  p="$(prefix_for "$agent")"
  echo "  $(printf '%-9s' "$agent") ${p}sdd | ${p}sdd-hub | ${p}sdd-spoke"
done
echo ""
echo "Proximo passo: abra a ferramenta e invoque o roteador (ex.: /sdd)."
