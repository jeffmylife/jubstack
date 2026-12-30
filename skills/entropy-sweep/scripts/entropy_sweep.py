#!/usr/bin/env python3
"""
entropy_sweep.py — Zero-dependency System-One collapse sensor (`typesafe-ai/jev-1.16.0`)
for Jubstack's `entropy-sweep` skill.

Empirically calibrated on `reference-32` (Admired vs. Collapsed explorations across
Architecture RFCs, Code, UI Reskins, and Visual/Ideation):
  * Lexical Vendi (AUC 0.55), Embedding Vendi (AUC 0.62; 0.12 inverted on code), and
    hand-coded heuristics (AUC 0.75) failed cross-modality collapse detection.
  * Direct pairwise Jev structural equivalence (`vendi_jev`, `max_collision`) achieved
    1.00 held-out AUC across all 4 modalities and ranked the true duplicate pair #1 on
    16/16 partial-collapse sets (~$0.0004/audit).

Subcommands (Python 3.9+ stdlib only):
  1. `audit`     — Scores K candidate options (text, code, HTML, or base64 PNG/JPEG)
                   in one parallel `typesafe-ai/jev-1.16.0` call, returning `STOP` /
                   `DISPLACE` / `EXPAND`, `vendi_jev`, `max_collision`, `anchor_lock`,
                   and ranked colliding pairs (suspected pairs >= 0.50).
  2. `decide`    — Offline `$0` decision rule from precomputed pairwise collision JSON.
  3. `self-test` — Zero-network deterministic test verifying Vendi math and decision gates.
"""

from __future__ import annotations

import argparse
import base64
import json
import math
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

SCHEMA_VERSION = "entropy-sweep/v2"
DEFAULT_JEV_MODEL = "typesafe-ai/jev-1.16.0"
DEFAULT_BASE_URL = "https://ai-gateway.vercel.sh/v4/ai"

# Calibrated gates from `reference-32` (dev-fitted STOP gate; pair suspicion floor 0.50
# so borderline ~0.79 collisions are never erroneously frozen during repair).
STOP_MAX_COLLISION = 0.805
PAIR_SUSPECT_THRESHOLD = 0.50
SHARED_FRAMING_DIAGNOSTIC_THRESHOLD = 0.70
RECOMMENDED_MAX_ITEMS = 10
MAX_QUESTIONS_PER_CALL = 60


def load_api_key() -> str:
    if os.environ.get("AI_GATEWAY_API_KEY"):
        return os.environ["AI_GATEWAY_API_KEY"].strip()
    key_file = Path.home() / ".keys" / "AI_GATEWAY_API_KEY"
    if key_file.exists():
        for line in key_file.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                line = line.split("=", 1)[1].strip().strip('"').strip("'")
            if line:
                return line
    raise RuntimeError(
        "Missing AI_GATEWAY_API_KEY (set env var or store in ~/.keys/AI_GATEWAY_API_KEY)."
    )


def symmetric_eigenvalues(matrix: List[List[float]], max_iter: int = 200, tol: float = 1e-11) -> List[float]:
    n = len(matrix)
    if n == 0:
        return []
    if n == 1:
        return [float(matrix[0][0])]
    a = [[float(matrix[i][j]) for j in range(n)] for i in range(n)]
    for _ in range(max_iter):
        max_off = 0.0
        p, q = 0, 1
        for i in range(n):
            for j in range(i + 1, n):
                val = abs(a[i][j])
                if val > max_off:
                    max_off = val
                    p, q = i, j
        if max_off < tol:
            break
        app, aqq, apq = a[p][p], a[q][q], a[p][q]
        if abs(apq) < tol:
            continue
        tau = (aqq - app) / (2.0 * apq)
        t = (1.0 / (abs(tau) + math.sqrt(1.0 + tau * tau))) * (1.0 if tau >= 0 else -1.0)
        c = 1.0 / math.sqrt(1.0 + t * t)
        s = t * c
        for k in range(n):
            if k != p and k != q:
                akp, akq = a[k][p], a[k][q]
                a[k][p] = a[p][k] = c * akp - s * akq
                a[k][q] = a[q][k] = s * akp + c * akq
        a[p][p] = c * c * app - 2.0 * s * c * apq + s * s * aqq
        a[q][q] = s * s * app + 2.0 * s * c * apq + c * c * aqq
        a[p][q] = a[q][p] = 0.0
    return [a[i][i] for i in range(n)]


def vendi_score(sim_matrix: List[List[float]]) -> float:
    """Exact Vendi Score V(K) = exp(-sum lambda_i ln lambda_i) over PSD trace-normalized K/n."""
    n = len(sim_matrix)
    if n == 0:
        return 0.0
    if n == 1:
        return 1.0
    norm_k = [[0.5 * (sim_matrix[i][j] + sim_matrix[j][i]) / n for j in range(n)] for i in range(n)]
    eigs = [max(0.0, e) for e in symmetric_eigenvalues(norm_k)]
    total = sum(eigs)
    if total <= 1e-12:
        return 1.0
    h = 0.0
    for e in eigs:
        p = e / total
        if p > 1e-12:
            h -= p * math.log(p)
    return min(float(n), max(1.0, math.exp(h)))


def decide_from_collisions(
    ids: List[str],
    pair_probs: List[Dict[str, Any]],
    anchor_probs: Optional[Dict[str, float]] = None,
    shared_framing: Optional[float] = None,
    stop_tau: float = STOP_MAX_COLLISION,
    suspect_tau: float = PAIR_SUSPECT_THRESHOLD,
) -> Dict[str, Any]:
    """
    Deterministic collapse verdict + culprit ranker from pairwise structural collision probs.
      * STOP:     max_collision < stop_tau (options are already structurally distinct -> 0 edits)
      * EXPAND:   connected components at stop_tau <= 1 (total collapse -> widen before committing)
      * DISPLACE: partial collapse -> inspect ranked suspected pairs (>= suspect_tau) and
                  invert their shared assumption (never hard-freeze borderline pairs!).
    """
    n = len(ids)
    idx_of = {cid: i for i, cid in enumerate(ids)}
    sim = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    ranked_pairs: List[Dict[str, Any]] = []

    for row in pair_probs:
        a, b = str(row["a"]), str(row["b"])
        p = max(0.0, min(1.0, float(row["p_same"])))
        if a in idx_of and b in idx_of:
            i, j = idx_of[a], idx_of[b]
            sim[i][j] = sim[j][i] = p
        ranked_pairs.append({"a": a, "b": b, "p_same": round(p, 4)})

    ranked_pairs.sort(key=lambda r: r["p_same"], reverse=True)
    max_col = ranked_pairs[0]["p_same"] if ranked_pairs else 0.0
    mean_col = sum(r["p_same"] for r in ranked_pairs) / len(ranked_pairs) if ranked_pairs else 0.0
    v = vendi_score(sim)

    # Count connected components at stop_tau to separate partial DISPLACE from total EXPAND
    parent = list(range(n))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for r in ranked_pairs:
        if r["p_same"] >= stop_tau and r["a"] in idx_of and r["b"] in idx_of:
            ra, rb = find(idx_of[r["a"]]), find(idx_of[r["b"]])
            if ra != rb:
                parent[ra] = rb
    components = len({find(i) for i in range(n)}) if n else 0

    if n <= 1 or max_col < stop_tau:
        verdict = "STOP"
    elif components <= 1:
        verdict = "EXPAND"
    else:
        verdict = "DISPLACE"

    suspected = [r for r in ranked_pairs if r["p_same"] >= suspect_tau]
    anchor_lock = (
        round(sum(anchor_probs.values()) / len(anchor_probs), 4)
        if anchor_probs
        else None
    )

    return {
        "schema_version": SCHEMA_VERSION,
        "verdict": verdict,
        "n": n,
        "vendi_jev": round(v / n, 4) if n else 0.0,
        "effective_basins": round(v, 4),
        "independent_components": components,
        "max_collision": round(max_col, 4),
        "mean_collision": round(mean_col, 4),
        "anchor_lock": anchor_lock,
        "shared_framing": round(shared_framing, 4) if shared_framing is not None else None,
        "framing_warning": (
            bool(shared_framing >= SHARED_FRAMING_DIAGNOSTIC_THRESHOLD)
            if shared_framing is not None
            else None
        ),
        "thresholds": {
            "stop_max_collision": stop_tau,
            "pair_suspect": suspect_tau,
            "shared_framing_diagnostic": SHARED_FRAMING_DIAGNOSTIC_THRESHOLD,
        },
        "suspected_pairs": suspected,
        "all_pairs": ranked_pairs,
    }


def _build_state_parts(brief: str, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    parts: List[Dict[str, Any]] = []
    if brief:
        parts.append({"type": "text", "text": f"Problem brief:\n{brief}\n"})
    for idx, it in enumerate(items):
        cid = str(it.get("id", f"opt_{idx+1}"))
        img_path = it.get("image_path")
        if img_path:
            p = Path(img_path)
            raw = p.read_bytes()
            mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
            parts.append({"type": "text", "text": f"\n--- Option {cid} (image) ---"})
            parts.append({"type": "image", "data": base64.b64encode(raw).decode("ascii"), "mediaType": mime})
        content = it.get("content") or it.get("text") or it.get("code") or it.get("html") or ""
        if content:
            parts.append({"type": "text", "text": f"\n--- Option {cid} ---\n{str(content)[:6000]}"})
    return parts


def chunk_questions(
    questions: Dict[str, Any],
    max_per_call: int = MAX_QUESTIONS_PER_CALL,
) -> List[Dict[str, Any]]:
    """Split large question maps into bounded batches so O(N^2) sweeps stay reliable."""
    if max_per_call <= 0:
        raise ValueError("max_per_call must be positive")
    keys = list(questions.keys())
    return [
        {k: questions[k] for k in keys[i : i + max_per_call]}
        for i in range(0, len(keys), max_per_call)
    ] or [{}]


def audit_with_jev(
    *,
    brief: str,
    items: List[Dict[str, Any]],
    api_key: str,
    model: str = DEFAULT_JEV_MODEL,
    base_url: str = DEFAULT_BASE_URL,
    timeout: float = 45.0,
) -> Dict[str, Any]:
    ids = [str(it.get("id", f"opt_{i+1}")) for i, it in enumerate(items)]
    questions: Dict[str, Any] = {}
    pair_keys: List[Tuple[str, str, str]] = []

    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            qk = f"pair_{i}_{j}"
            pair_keys.append((qk, ids[i], ids[j]))
            questions[qk] = {
                "type": "boolean",
                "instructions": (
                    f"Ignoring surface wording, variable/vendor names, color palettes, CSS styling, "
                    f"and minor framing tweaks, do Option {ids[i]} and Option {ids[j]} rely on the "
                    f"SAME underlying architectural mechanism, algorithm, layout topology, or visual composition?"
                ),
            }
        questions[f"anchor_{i}"] = {
            "type": "boolean",
            "instructions": (
                f"Does Option {ids[i]} stay inside a conventional/default template or obvious cliché "
                f"for this brief rather than taking a structurally distinct paradigm?"
            ),
        }

    if len(ids) >= 2:
        questions["shared_framing"] = {
            "type": "boolean",
            "instructions": (
                "Ignoring surface differences between individual widgets, channels, or tactics, "
                "do ALL options stay trapped inside the SAME unchallenged problem framing, assumption, "
                "or solution layer rather than spanning genuinely different levers?"
            ),
        }

    url = f"{base_url.rstrip('/')}/decision-model"
    state_parts = _build_state_parts(brief, items)
    batches = chunk_questions(questions, MAX_QUESTIONS_PER_CALL)
    warnings: List[str] = []
    if len(ids) > RECOMMENDED_MAX_ITEMS:
        msg = (
            f"Large candidate set (n={len(ids)}, {len(questions)} probes across "
            f"{len(batches)} Jev call(s)); consider pre-shortlisting to <= {RECOMMENDED_MAX_ITEMS} options."
        )
        warnings.append(msg)
        print(f"Warning: {msg}", file=sys.stderr)

    results: Dict[str, Any] = {}
    for batch in batches:
        payload = {"stateParts": state_parts, "questions": batch}
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "ai-gateway-protocol-version": "0.0.1",
                "ai-gateway-auth-method": "api-key",
                "ai-decision-model-specification-version": "4",
                "ai-model-id": model,
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                body = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:300]
            raise RuntimeError(f"HTTP {exc.code}: {detail}") from exc
        batch_results = body.get("results") or body.get("answers") or {}
        if isinstance(batch_results, dict):
            results.update(batch_results)

    def true_prob(key: str) -> float:
        entry = results.get(key) or {}
        if isinstance(entry, dict):
            if "probability" in entry:
                return float(entry["probability"])
            probs = entry.get("probabilities") or {}
            if "true" in probs:
                return float(probs["true"])
            if True in probs:
                return float(probs[True])
        return 0.0

    pair_probs = [{"a": a, "b": b, "p_same": true_prob(qk)} for qk, a, b in pair_keys]
    anchor_probs = {ids[i]: round(true_prob(f"anchor_{i}"), 4) for i in range(len(ids))}
    sf = round(true_prob("shared_framing"), 4) if len(ids) >= 2 else None

    out = decide_from_collisions(ids, pair_probs, anchor_probs=anchor_probs, shared_framing=sf)
    out["model"] = model
    out["anchor_by_option"] = anchor_probs
    out["batches"] = len(batches)
    if warnings:
        out["warnings"] = warnings
    return out


def run_self_test() -> int:
    # 1. Exact Vendi math
    assert abs(vendi_score([[1, 1, 1], [1, 1, 1], [1, 1, 1]]) - 1.0) < 1e-6
    assert abs(vendi_score([[1, 0, 0], [0, 1, 0], [0, 0, 1]]) - 3.0) < 1e-6

    # 2. Healthy admired set -> STOP (zero edits); shared_framing is diagnostic-only (never overrides STOP)
    ids = ["A", "B", "C", "D"]
    d_stop = decide_from_collisions(ids, [
        {"a": "A", "b": "B", "p_same": 0.12}, {"a": "A", "b": "C", "p_same": 0.18},
        {"a": "A", "b": "D", "p_same": 0.09}, {"a": "B", "b": "C", "p_same": 0.21},
        {"a": "B", "b": "D", "p_same": 0.15}, {"a": "C", "b": "D", "p_same": 0.10},
    ], shared_framing=0.14)
    assert d_stop["verdict"] == "STOP" and d_stop["vendi_jev"] > 0.90 and len(d_stop["suspected_pairs"]) == 0
    assert d_stop["framing_warning"] is False
    d_diag = decide_from_collisions(ids, [
        {"a": "A", "b": "B", "p_same": 0.39}, {"a": "A", "b": "C", "p_same": 0.25},
        {"a": "A", "b": "D", "p_same": 0.18}, {"a": "B", "b": "C", "p_same": 0.31},
        {"a": "B", "b": "D", "p_same": 0.22}, {"a": "C", "b": "D", "p_same": 0.20},
    ], shared_framing=0.92)
    assert d_diag["verdict"] == "STOP" and d_diag["framing_warning"] is True

    # 3. Partial collapse (1 duplicate pair + 1 borderline 0.72 pair) -> DISPLACE, BOTH surfaced in suspected_pairs
    d_disp = decide_from_collisions(ids, [
        {"a": "A", "b": "B", "p_same": 0.94}, {"a": "A", "b": "C", "p_same": 0.14},
        {"a": "A", "b": "D", "p_same": 0.11}, {"a": "B", "b": "C", "p_same": 0.16},
        {"a": "B", "b": "D", "p_same": 0.13}, {"a": "C", "b": "D", "p_same": 0.72},
    ])
    assert d_disp["verdict"] == "DISPLACE" and len(d_disp["suspected_pairs"]) == 2

    # 4. Total collapse -> EXPAND
    d_exp = decide_from_collisions(ids, [
        {"a": a, "b": b, "p_same": 0.96}
        for i, a in enumerate(ids) for b in ids[i + 1 :]
    ])
    assert d_exp["verdict"] == "EXPAND" and d_exp["independent_components"] == 1

    # 5. Large-N batching preserves all keys without loss or overlap
    big_q = {f"q_{i}": {"type": "boolean"} for i in range(135)}
    batches = chunk_questions(big_q, max_per_call=60)
    assert len(batches) == 3 and [len(b) for b in batches] == [60, 60, 15]
    assert set().union(*batches) == set(big_q.keys())

    print(json.dumps({
        "schema_version": SCHEMA_VERSION,
        "self_test": "PASS",
        "stop_vendi": d_stop["vendi_jev"],
        "displace_suspects": len(d_disp["suspected_pairs"]),
        "expand_vendi": d_exp["vendi_jev"],
        "batch_sizes": [len(b) for b in batches],
    }))
    return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Jubstack entropy-sweep System-One collapse sensor")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_aud = sub.add_parser("audit", help="Audit candidate options via pinned Jev structural kernel")
    p_aud.add_argument("--input", type=str, default="-", help="JSON path ({brief, items}) or '-' for stdin")
    p_aud.add_argument("--model", type=str, default=DEFAULT_JEV_MODEL)
    p_aud.add_argument("--base-url", type=str, default=DEFAULT_BASE_URL)

    p_dec = sub.add_parser("decide", help="Offline $0 collapse verdict from pairwise collision JSON")
    p_dec.add_argument("--input", type=str, default="-", help="JSON path ({ids, pair_probs}) or '-' for stdin")

    sub.add_parser("self-test", help="Zero-network deterministic self-test")

    args = parser.parse_args(argv)
    if args.cmd == "self-test":
        return run_self_test()
    if args.cmd == "decide":
        raw = sys.stdin.read() if args.input == "-" else Path(args.input).read_text()
        data = json.loads(raw)
        print(json.dumps(decide_from_collisions(data["ids"], data["pair_probs"], data.get("anchor_probs"), data.get("shared_framing")), indent=2))
        return 0
    if args.cmd == "audit":
        raw = sys.stdin.read() if args.input == "-" else Path(args.input).read_text()
        data = json.loads(raw)
        items = data["items"] if isinstance(data, dict) and "items" in data else data
        brief = data.get("brief", "") if isinstance(data, dict) else ""
        res = audit_with_jev(
            brief=brief,
            items=items,
            api_key=load_api_key(),
            model=args.model,
            base_url=args.base_url,
        )
        print(json.dumps(res, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
