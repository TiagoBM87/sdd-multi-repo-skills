#!/usr/bin/env python3
"""Controle de execucao SDD: dependencias entre spokes e etapas locais.

Dois modos:

  Hub (--hub-root): usa specs/<feature>/dependency-graph.json como grafo e
  .specify/sdd/manifest.json como estado autoritativo. Pode autorizar um token
  de gate (--authorize) para um spoke downstream.

  Spoke (--spoke-root): usa a copia do grafo enviada no PR, o token
  .specify/sdd/gate.json e o estado local .specify/sdd/state.json. Nao faz
  network e nao escreve no repositorio do Hub.

Estados, em ordem:
  pending -> prepared -> pr_created -> spec_received -> planned -> tasked
          -> implemented -> converged
  'blocked' e 'failed' sao terminais e sempre bloqueiam.

Codigos de saida: 0 = liberado, 2 = bloqueado, 3 = erro de uso/IO.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

STEP_RESULT = {
    "spec_received": "spec_received",
    "plan": "planned",
    "tasks": "tasked",
    "implement": "implemented",
    "converge": "converged",
}
STEP_PREREQ = {
    "spec_received": None,
    "plan": "spec_received",
    "tasks": "planned",
    "implement": "tasked",
    "converge": "implemented",
}
STATE_ORDER = [
    "pending",
    "prepared",
    "pr_created",
    "spec_received",
    "planned",
    "tasked",
    "implemented",
    "converged",
]


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def read_json(path: Path) -> dict:
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (json.JSONDecodeError, OSError) as exc:
        raise ValueError(f"nao foi possivel ler {path}: {exc}") from exc


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def idx(state) -> int:
    try:
        return STATE_ORDER.index(state)
    except (ValueError, TypeError):
        return -1


def by_id(items) -> dict:
    if not isinstance(items, list):
        return {}
    return {item.get("id"): item for item in items if isinstance(item, dict) and item.get("id")}


def validate_graph(graph: dict) -> list[str]:
    """Integridade referencial e deteccao de ciclos. Nao avalia estados."""
    errors: list[str] = []
    spokes = graph.get("spokes", [])
    if not isinstance(spokes, list) or not spokes:
        return ["dependency-graph.json nao contem nenhum spoke"]

    ids = [s.get("id") for s in spokes if isinstance(s, dict) and s.get("id")]
    if len(ids) != len(spokes):
        errors.append("existe spoke sem 'id'")
    if len(ids) != len(set(ids)):
        errors.append("ids de spoke duplicados")

    known = set(ids)
    deps: dict[str, list[str]] = {}
    for spoke in spokes:
        if not isinstance(spoke, dict) or not spoke.get("id"):
            continue
        sid = spoke["id"]
        dep_list = spoke.get("depends_on") or []
        if not isinstance(dep_list, list):
            errors.append(f"{sid}: depends_on deve ser uma lista")
            dep_list = []
        deps[sid] = [d for d in dep_list if isinstance(d, str)]
        for dep in deps[sid]:
            if dep == sid:
                errors.append(f"{sid}: dependencia de si mesmo")
            elif dep not in known:
                errors.append(f"{sid}: depends_on desconhecido '{dep}'")
        gate = spoke.get("gate")
        if gate and gate.get("required_state") not in STATE_ORDER:
            errors.append(f"{sid}: gate.required_state invalido '{gate.get('required_state')}'")

    color: dict[str, int] = {}

    def visit(node: str, trail: list[str]) -> None:
        color[node] = 1
        for dep in deps.get(node, []):
            if color.get(dep) == 1:
                errors.append(f"ciclo detectado: {' -> '.join(trail + [node, dep])}")
            elif color.get(dep, 0) == 0:
                visit(dep, trail + [node])
        color[node] = 2

    for sid in deps:
        if color.get(sid, 0) == 0:
            visit(sid, [])
    return errors


def evaluate_hub(graph: dict, manifest: dict, spoke_id: str, step: str, activation: bool):
    blockers: list[str] = []
    evidence: list[dict] = []
    requirements: list[dict] = []

    node = by_id(graph.get("spokes", [])).get(spoke_id)
    if not node:
        return False, [f"spoke '{spoke_id}' nao existe no dependency-graph.json"], [], []

    entry = by_id(manifest.get("spokes", [])).get(spoke_id)
    if not entry:
        blockers.append(f"spoke '{spoke_id}' nao existe no manifest.json")
    else:
        status = entry.get("status")
        if status in ("blocked", "failed"):
            blockers.append(f"spoke '{spoke_id}' esta '{status}'")
        if not activation:
            prereq = STEP_PREREQ[step]
            if prereq and idx(status) < idx(prereq):
                blockers.append(
                    f"etapa '{step}' requer '{prereq}' no spoke; estado atual: '{status}'"
                )

    gate = node.get("gate") or {}
    for dep in node.get("depends_on") or []:
        required = gate.get("required_state") or "converged"
        need_evidence = bool(gate.get("evidence"))
        dep_entry = by_id(manifest.get("spokes", [])).get(dep)
        dep_status = (dep_entry or {}).get("status")
        dep_evidence = (dep_entry or {}).get("gate_evidence")
        if not dep_entry:
            blockers.append(f"dependencia '{dep}' sem entrada no manifest.json")
        else:
            if idx(dep_status) < idx(required):
                blockers.append(
                    f"'{spoke_id}' depende de '{dep}' em '{required}'; estado atual: '{dep_status}'"
                )
            if need_evidence and not dep_evidence:
                blockers.append(f"gate de '{dep}' exige evidencia, mas gate_evidence esta vazio")
        evidence.append({"spoke": dep, "state": dep_status, "evidence": dep_evidence})
        requirements.append(
            {
                "spoke": dep,
                "required_state": required,
                "state_at_check": dep_status,
                "evidence_required": need_evidence,
                "evidence_at_check": dep_evidence,
            }
        )

    return not blockers, blockers, evidence, requirements


def evaluate_spoke(graph: dict, state: dict, token: dict, spoke_id: str, step: str, activation: bool):
    blockers: list[str] = []
    evidence: list[dict] = []

    node = by_id(graph.get("spokes", [])).get(spoke_id)
    if not node:
        return False, [f"spoke '{spoke_id}' ausente no grafo local"], [], []
    if not token:
        return False, [
            "token de gate ausente: .specify/sdd/gate.json "
            "(no Hub: @sdd-hub gate <feature> <spoke> --authorize)"
        ], [], []
    if token.get("authorized") is not True:
        blockers.append("token de gate nao autorizado")
    if token.get("spoke_id") != spoke_id:
        blockers.append(f"token e do spoke '{token.get('spoke_id')}', esperado '{spoke_id}'")
    if token.get("feature") and graph.get("feature") and token["feature"] != graph["feature"]:
        blockers.append("token pertence a outra feature")

    expected = set(node.get("depends_on") or [])
    actual = set(token.get("depends_on") or [])
    if expected != actual:
        blockers.append(
            f"token desatualizado: depends_on {sorted(actual)} != {sorted(expected)}"
        )

    for req in token.get("requirements", []):
        dep = req.get("spoke")
        required = req.get("required_state") or "converged"
        observed = req.get("state_at_check")
        if idx(observed) < idx(required):
            blockers.append(
                f"dependencia '{dep}' estava '{observed}' no token; exige '{required}'"
            )
        if req.get("evidence_required") and not req.get("evidence_at_check"):
            blockers.append(f"evidencia da dependencia '{dep}' ausente no token")
        evidence.append(
            {"spoke": dep, "state": observed, "evidence": req.get("evidence_at_check")}
        )

    if not activation:
        prereq = STEP_PREREQ[step]
        local_steps = state.get("steps", {}) if isinstance(state.get("steps"), dict) else {}
        if prereq and (local_steps.get(prereq) or {}).get("status") != "done":
            blockers.append(
                f"etapa local anterior '{prereq}' nao concluida em .specify/sdd/state.json"
            )

    return not blockers, blockers, evidence, []


def record_spoke(path: Path, feature: str, spoke_id: str, step: str) -> None:
    state = read_json(path)
    steps = state.get("steps")
    if not isinstance(steps, dict):
        steps = {}
    steps[STEP_RESULT[step]] = {"status": "done", "at": now_iso()}
    state["steps"] = steps
    state["feature"] = feature
    state["spoke_id"] = spoke_id
    state["updated_at"] = now_iso()
    write_json(path, state)


def record_hub(path: Path, spoke_id: str, state_value: str, evidence: str | None) -> None:
    manifest = read_json(path)
    entries = manifest.get("spokes")
    if not isinstance(entries, list):
        entries = []
    entry = next((e for e in entries if isinstance(e, dict) and e.get("id") == spoke_id), None)
    if entry is None:
        entry = {"id": spoke_id}
        entries.append(entry)
    entry["status"] = state_value
    if evidence:
        entry["gate_evidence"] = evidence
    entry["updated_at"] = now_iso()
    manifest["spokes"] = entries
    manifest["updated_at"] = now_iso()
    write_json(path, manifest)


def authorize(path: Path, manifest_path: Path, feature: str, spoke_id: str, requirements: list[dict]) -> None:
    token = {
        "version": 1,
        "feature": feature,
        "spoke_id": spoke_id,
        "authorized": True,
        "depends_on": [req["spoke"] for req in requirements],
        "requirements": requirements,
        "authorized_at": now_iso(),
    }
    write_json(path, token)

    manifest = read_json(manifest_path)
    entries = manifest.get("spokes")
    if isinstance(entries, list):
        entry = next((e for e in entries if isinstance(e, dict) and e.get("id") == spoke_id), None)
        if entry is not None:
            entry["gate_authorized"] = True
            entry["gate_authorized_at"] = token["authorized_at"]
            manifest["updated_at"] = now_iso()
            write_json(manifest_path, manifest)


def main() -> int:
    parser = argparse.ArgumentParser(description="Verifica gates de execucao SDD")
    roots = parser.add_mutually_exclusive_group(required=True)
    roots.add_argument("--hub-root", help="Caminho absoluto do repositorio Hub")
    roots.add_argument("--spoke-root", help="Caminho absoluto do repositorio Spoke")
    parser.add_argument("--feature", required=True)
    parser.add_argument("--spoke", required=True)
    parser.add_argument("--step", choices=list(STEP_RESULT), default="plan")
    parser.add_argument("--activation", action="store_true", help="Verifica ativacao de feature flag")
    parser.add_argument("--authorize", action="store_true", help="Hub: emite token de gate")
    parser.add_argument("--record", action="store_true", help="Spoke: registra etapa concluida")
    parser.add_argument("--record-state", help="Hub: grava status do spoke no manifest")
    parser.add_argument("--evidence", help="Evidencia do gate ao usar --record-state")
    parser.add_argument("--validate-only", action="store_true", help="So valida o grafo")
    args = parser.parse_args()

    mode = "hub" if args.hub_root else "spoke"
    if args.authorize and mode != "hub":
        print(json.dumps({"allowed": False, "blockers": ["--authorize so funciona com --hub-root"]}, ensure_ascii=False))
        return 3
    if args.record_state is not None and mode != "hub":
        print(json.dumps({"allowed": False, "blockers": ["--record-state so funciona com --hub-root"]}, ensure_ascii=False))
        return 3
    if args.record and mode != "spoke":
        print(json.dumps({"allowed": False, "blockers": ["--record so funciona com --spoke-root"]}, ensure_ascii=False))
        return 3
    if args.record and args.record_state is not None:
        print(json.dumps({"allowed": False, "blockers": ["--record e --record-state sao mutuamente exclusivos"]}, ensure_ascii=False))
        return 3

    try:
        base = Path(args.hub_root or args.spoke_root).expanduser().resolve()
        feature_dir = base / "specs" / args.feature
        graph_path = feature_dir / "dependency-graph.json"
        if not graph_path.is_file():
            blockers = [
                f"grafo ausente: {graph_path}. Rode @sdd-hub delegate {args.feature} para gerar o .json."
            ]
            print(json.dumps({
                "feature": args.feature, "spoke": args.spoke, "mode": mode,
                "allowed": False, "blockers": blockers,
            }, ensure_ascii=False, indent=2))
            return 2

        graph = read_json(graph_path)
        graph_errors = validate_graph(graph)

        if args.validate_only:
            print(json.dumps({
                "feature": args.feature,
                "mode": mode,
                "valid": not graph_errors,
                "blockers": graph_errors,
            }, ensure_ascii=False, indent=2))
            return 0 if not graph_errors else 2

        if mode == "hub":
            manifest_path = base / ".specify" / "sdd" / "manifest.json"
            token_path = feature_dir / "gates" / f"{args.spoke}.json"
            manifest = read_json(manifest_path)

            if args.record_state is not None:
                if graph_errors:
                    print(json.dumps({"allowed": False, "blockers": graph_errors}, ensure_ascii=False, indent=2))
                    return 2
                record_hub(manifest_path, args.spoke, args.record_state, args.evidence)
                print(json.dumps({
                    "feature": args.feature, "spoke": args.spoke, "mode": mode,
                    "recorded_state": args.record_state, "allowed": True, "blockers": [],
                }, ensure_ascii=False, indent=2))
                return 0

            allowed, blockers, evidence, requirements = evaluate_hub(
                graph, manifest, args.spoke, args.step, args.activation
            )
            blockers = graph_errors + blockers

            if args.authorize and not blockers:
                authorize(token_path, manifest_path, args.feature, args.spoke, requirements)

            result = {
                "feature": args.feature,
                "spoke": args.spoke,
                "step": args.step,
                "mode": mode,
                "activation": args.activation,
                "allowed": not blockers,
                "blockers": blockers,
                "evidence": evidence,
            }
            if args.authorize and not blockers:
                result["token"] = str(token_path)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0 if not blockers else 2

        state_path = base / ".specify" / "sdd" / "state.json"
        token_path = base / ".specify" / "sdd" / "gate.json"

        if args.record:
            if graph_errors:
                print(json.dumps({"allowed": False, "blockers": graph_errors}, ensure_ascii=False, indent=2))
                return 2
            record_spoke(state_path, args.feature, args.spoke, args.step)
            print(json.dumps({
                "feature": args.feature, "spoke": args.spoke, "mode": mode,
                "recorded_step": STEP_RESULT[args.step], "allowed": True, "blockers": [],
            }, ensure_ascii=False, indent=2))
            return 0

        allowed, blockers, evidence, _ = evaluate_spoke(
            graph, read_json(state_path), read_json(token_path),
            args.spoke, args.step, args.activation,
        )
        blockers = graph_errors + blockers
        print(json.dumps({
            "feature": args.feature,
            "spoke": args.spoke,
            "step": args.step,
            "mode": mode,
            "activation": args.activation,
            "allowed": not blockers,
            "blockers": blockers,
            "evidence": evidence,
        }, ensure_ascii=False, indent=2))
        return 0 if not blockers else 2

    except ValueError as exc:
        print(json.dumps({"allowed": False, "blockers": [str(exc)]}, ensure_ascii=False, indent=2))
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
