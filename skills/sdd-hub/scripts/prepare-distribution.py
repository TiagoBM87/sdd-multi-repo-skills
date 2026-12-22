#!/usr/bin/env python3
"""Prepara o pacote de distribuição de uma Spec-Delta para um spoke.

Não faz network, não faz push, não altera o spoke. Apenas grava arquivos no Hub
(specs/<feature>/distribution/<spoke>/) e atualiza .specify/sdd/manifest.json.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path


def read_json(path: Path) -> dict:
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def render(text: str, values: dict[str, str]) -> str:
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", str(value))
    return text


def copy_diagrams(src: Path, dst: Path) -> list[Path]:
    """Copia um diretório de diagramas, preservando subpastas. Retorna os caminhos relativos."""
    if not src.is_dir():
        return []
    dst.mkdir(parents=True, exist_ok=True)
    copied: list[Path] = []
    for path in sorted(src.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(src)
        target = dst / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
        copied.append(rel)
    return copied


def find_prd(feature_dir: Path) -> Path | None:
    """Localiza um PRD opcional em specs/<feature>/prd.*."""
    if not feature_dir.is_dir():
        return None
    candidates = sorted(p for p in feature_dir.glob("prd.*") if p.is_file())
    return candidates[0] if candidates else None


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepara pacote de distribuição SDD para um spoke")
    parser.add_argument("--hub-root", required=True, help="Caminho absoluto do repositório Hub")
    parser.add_argument("--feature", required=True, help="ID da feature, ex.: 042-novo-produto")
    parser.add_argument("--spoke", required=True, help="ID do spoke conforme service-map/config")
    parser.add_argument("--skill-root", required=True, help="Diretório da skill sdd-hub")
    parser.add_argument(
        "--spoke-skill-root",
        default=str(Path.home() / ".config" / "opencode" / "skills" / "sdd-spoke"),
        help="Diretório da skill sdd-spoke",
    )
    parser.add_argument(
        "--speckit-pending",
        action="store_true",
        help="Inclui o marcador de pendência de instalação do spec-kit",
    )
    args = parser.parse_args()

    hub_root = Path(args.hub_root).expanduser().resolve()
    skill_root = Path(args.skill_root).expanduser().resolve()
    spoke_skill_root = Path(args.spoke_skill_root).expanduser().resolve()

    config = read_json(hub_root / ".specify" / "sdd" / "config.json")
    if config.get("role") != "hub":
        print("ERRO: config.json do repositório não declara role='hub'.", file=sys.stderr)
        return 2

    manifest_path = hub_root / ".specify" / "sdd" / "manifest.json"
    manifest = read_json(manifest_path)
    entries = manifest.get("spokes", [])
    entry = next((e for e in entries if e.get("id") == args.spoke), None) or {}
    spoke_cfg = next((s for s in config.get("spokes", []) if s.get("id") == args.spoke), None) or {}

    repo = entry.get("repo") or spoke_cfg.get("repo") or args.spoke
    local_path = entry.get("local_path") or spoke_cfg.get("local_path")
    wave = entry.get("wave") or spoke_cfg.get("wave") or 1
    flag = entry.get("feature_flag") or spoke_cfg.get("feature_flag")

    feature_dir = hub_root / "specs" / args.feature
    handoff = feature_dir / "handoffs" / f"{args.spoke}.md"
    if not handoff.is_file():
        print(f"ERRO: handoff não encontrado: {handoff}", file=sys.stderr)
        return 3

    now = datetime.now(timezone.utc)
    branch = f"sdd/{args.feature}/{args.spoke}"
    values = {
        "FEATURE": args.feature,
        "SPOKE_ID": args.spoke,
        "SPOKE_REPO": repo,
        "HUB_REPO": config.get("hub_repo", ""),
        "WAVE": str(wave),
        "FEATURE_FLAG": f"`{flag}`" if flag else "Nenhuma",
        "DEPENDENCIAS": entry.get("dependencies") or spoke_cfg.get("dependencies") or "Ver dependency-graph.md",
        "DATA": now.date().isoformat(),
        "BRANCH": branch,
    }

    payload = feature_dir / "distribution" / args.spoke
    payload.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(handoff, payload / "spec.md")

    macro_diagrams = copy_diagrams(
        hub_root / ".specify" / "memory" / "diagrams",
        payload / "diagrams" / "macro",
    )
    feature_diagrams = copy_diagrams(
        feature_dir / "diagrams",
        payload / "diagrams" / "feature",
    )

    prd_src = find_prd(feature_dir)
    prd_name = prd_src.name if prd_src else None
    if prd_src:
        shutil.copyfile(prd_src, payload / prd_src.name)

    write_json(
        payload / "source.json",
        {
            "hub_repo": config.get("hub_repo", ""),
            "feature": args.feature,
            "spoke_id": args.spoke,
            "wave": wave,
            "feature_flag": flag,
            "generated_at": now.isoformat(timespec="seconds"),
            "prd": prd_name,
            "diagrams": {
                "macro": [r.as_posix() for r in macro_diagrams],
                "feature": [r.as_posix() for r in feature_diagrams],
            },
        },
    )

    graph_src = feature_dir / "dependency-graph.json"
    has_graph = graph_src.is_file()
    if has_graph:
        shutil.copyfile(graph_src, payload / "dependency-graph.json")
    else:
        print(
            "AVISO: dependency-graph.json ausente; o gate no spoke ficara bloqueado. "
            f"Rode @sdd-hub delegate {args.feature}.",
            file=sys.stderr,
        )

    gate_src = feature_dir / "gates" / f"{args.spoke}.json"
    has_gate = gate_src.is_file()
    if has_gate:
        shutil.copyfile(gate_src, payload / "gate.json")

    pr_template_path = skill_root / "templates" / "pr-body.md"
    if not pr_template_path.is_file():
        print(f"ERRO: template não encontrado: {pr_template_path}", file=sys.stderr)
        return 4
    pr_body = render(pr_template_path.read_text(encoding="utf-8-sig"), values)
    (payload / "PR-BODY.md").write_text(pr_body.rstrip() + "\n", encoding="utf-8")

    if args.speckit_pending:
        pending_src = spoke_skill_root / "templates" / "pending-speckit.md"
        if pending_src.is_file():
            pending_text = render(pending_src.read_text(encoding="utf-8-sig"), values)
        else:
            pending_text = (
                f"# Pendência: instalação do Spec Kit\n\n"
                f"Spec `{args.feature}` recebida de `{config.get('hub_repo', '')}`. "
                "Instale o spec-kit antes de executar plan/tasks/implement.\n"
            )
        (payload / "pending-speckit.md").write_text(pending_text.rstrip() + "\n", encoding="utf-8")

    copy_commands = []
    if has_graph:
        copy_commands.append(
            f'Copy-Item "{payload / "dependency-graph.json"}" "{local_path or "<spoke>"}/specs/{args.feature}/dependency-graph.json" -Force'
        )
    if has_gate:
        copy_commands.append(
            f'Copy-Item "{payload / "gate.json"}" "{local_path or "<spoke>"}/.specify/sdd/gate.json" -Force'
        )
    if prd_name:
        copy_commands.append(
            f'Copy-Item "{payload / prd_name}" "{local_path or "<spoke>"}/specs/{args.feature}/{prd_name}" -Force'
        )
    if macro_diagrams:
        target_dir = f'{local_path or "<spoke>"}/.specify/memory/diagrams'
        copy_commands.append(f'New-Item -ItemType Directory -Force "{target_dir}"')
        for rel in macro_diagrams:
            copy_commands.append(
                f'Copy-Item "{payload / "diagrams" / "macro" / rel}" "{target_dir}/{rel.as_posix()}" -Force'
            )
    if feature_diagrams:
        target_dir = f'{local_path or "<spoke>"}/specs/{args.feature}/diagrams'
        copy_commands.append(f'New-Item -ItemType Directory -Force "{target_dir}"')
        for rel in feature_diagrams:
            copy_commands.append(
                f'Copy-Item "{payload / "diagrams" / "feature" / rel}" "{target_dir}/{rel.as_posix()}" -Force'
            )

    git_add_targets = [f"specs/{args.feature}", ".specify/sdd"]
    if macro_diagrams:
        git_add_targets.append(".specify/memory/diagrams")

    git_commands = [
        f'git -C "{local_path}" switch -C "{branch}"' if local_path else "# local_path ausente: use gh repo clone ou API do GitHub",
        f'New-Item -ItemType Directory -Force "{local_path or "<spoke>"}/specs/{args.feature}"',
        f'Copy-Item "{payload / "spec.md"}" "{local_path or "<spoke>"}/specs/{args.feature}/spec.md" -Force',
        f'New-Item -ItemType Directory -Force "{local_path or "<spoke>"}/.specify/sdd"',
        f'Copy-Item "{payload / "source.json"}" "{local_path or "<spoke>"}/.specify/sdd/source.json" -Force',
        *copy_commands,
        f'git -C "{local_path or "<spoke>"}" add {" ".join(git_add_targets)}',
        f'git -C "{local_path or "<spoke>"}" commit -m "docs(sdd): spec-delegada {args.feature} de {config.get("hub_repo", "")}"',
        f'git -C "{local_path or "<spoke>"}" push -u origin "{branch}"',
        f'gh pr create --repo "{repo}" --base main --head "{branch}" --title "SDD {args.feature}: Spec-Delta para {args.spoke}" --body-file "{payload / "PR-BODY.md"}"',
    ]
    write_json(
        payload / "plan.json",
        {
            "feature": args.feature,
            "spoke": args.spoke,
            "repo": repo,
            "local_path": local_path,
            "branch": branch,
            "base": "main",
            "files": ["specs/<feature>/spec.md", ".specify/sdd/source.json"]
            + ([f"specs/{args.feature}/{prd_name}"] if prd_name else [])
            + (["specs/<feature>/dependency-graph.json"] if has_graph else [])
            + ([".specify/sdd/gate.json"] if has_gate else [])
            + ([".specify/sdd/pending-speckit.md"] if args.speckit_pending else [])
            + [f".specify/memory/diagrams/{r.as_posix()}" for r in macro_diagrams]
            + [f"specs/{args.feature}/diagrams/{r.as_posix()}" for r in feature_diagrams],
            "commands": git_commands,
            "compare_url_without_gh": (
                f"https://github.com/{repo}/compare/main...{branch}?expand=1" if "/" in repo else None
            ),
        },
    )

    updated = {**entry, **{
        "id": args.spoke,
        "repo": repo,
        "handoff": f"specs/{args.feature}/handoffs/{args.spoke}.md",
        "status": "prepared",
        "payload": str(payload.relative_to(hub_root)).replace("\\", "/"),
        "updated_at": now.isoformat(timespec="seconds"),
    }}
    if entry:
        entries[entries.index(entry)] = updated
    else:
        entries.append(updated)

    manifest["feature"] = args.feature
    manifest["hub_repo"] = config.get("hub_repo", "")
    manifest["spokes"] = entries
    manifest["updated_at"] = now.isoformat(timespec="seconds")
    write_json(manifest_path, manifest)

    print(json.dumps({
        "payload": str(payload),
        "handoff": str(handoff),
        "status": "prepared",
        "pr_url_requires_confirmation": True,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
