#!/usr/bin/env python3
"""
suite_audit.py — audit the trigger suite itself before trusting a score on it.

  lexical   ($0)   Bag-of-words matcher. High score = the prompts repeat the descriptions' words.
  --router MODEL   A real LLM (via the `claude` CLI, no tools or skills) picks every skill it would load.
                   Arms: full descriptions, descriptions without "(not ...)" clauses, names only.
                   Also routes suites/ordinary_v1.jsonl: 122 everyday prompts written by a model that
                   never saw the catalog, so the fire rate there estimates over-triggering.

If a dumb matcher or bare names score close to the real descriptions, the suite cannot tell a better
description from a worse one, and tuning against it is overfitting.

  python3 evals/suite_audit.py
  python3 evals/suite_audit.py --router haiku --reps 2
"""
from __future__ import annotations

import argparse
import json
import math
import random
import re
import subprocess
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from trigger_eval import load_catalog, load_suite

SUITES = Path(__file__).parent / "suites"
NOT_CLAUSE = re.compile(r"\s*\(not [^)]*\)")
STOP = set("a an the and or of to in on for with our we my i is are be by before after it its this that so how do does not into from as at us you your without any all each every when what which can help".split())
ARMS = {
    "full": lambda s: f"- {s['name']}: {s['description']}",
    "no_not_clause": lambda s: f"- {s['name']}: {NOT_CLAUSE.sub('', s['description'])}",
    "names_only": lambda s: f"- {s['name']}",
}


def lexical(catalog: List[Dict[str, str]], suite: List[Dict[str, Any]]) -> Dict[str, Any]:
    def tokens(text: str) -> List[str]:
        return [re.sub(r"(ing|ed|es|s)$", "", w) for w in re.findall(r"[a-z]{3,}", text.lower()) if w not in STOP]

    docs = {s["name"]: set(tokens(s["name"] + " " + s["description"])) for s in catalog}
    df = Counter(w for d in docs.values() for w in d)
    idf = {w: math.log(1 + len(docs) / n) for w, n in df.items()}
    norm = {n: math.sqrt(sum(idf[w] ** 2 for w in d)) for n, d in docs.items()}
    hits: Dict[str, List[bool]] = {}
    for case in suite:
        if case["expected"] == "none":
            continue
        q = set(tokens(case["prompt"]))
        best = max(docs, key=lambda n: sum(idf[w] for w in q & docs[n]) / norm[n])
        for key in ("all", case["slice"], case["split"]):
            hits.setdefault(key, []).append(best == case["expected"])
    return {k: {"n": len(v), "top1": round(sum(v) / len(v), 3)} for k, v in hits.items()}


def route(model: str, arm: str, catalog: List[Dict[str, str]], prompts: List[str]) -> Any:
    ask = (
        "Available skills:\n" + "\n".join(map(ARMS[arm], catalog))
        + "\n\nFor each numbered user request below, judged independently, list every skill you would actually "
        "load before answering, best first. Use [] when none is needed; most ordinary requests need none.\n"
        "Return one JSON object mapping request number to a list of skill names.\n\n"
        + "\n".join(f"{i}. {p}" for i, p in enumerate(prompts, 1))
    )
    with tempfile.TemporaryDirectory() as cwd:
        p = subprocess.run(
            ["claude", "-p", "--model", model, "--tools", "", "--setting-sources", "", "--strict-mcp-config",
             "--disable-slash-commands", "--no-session-persistence", "--output-format", "json", "--system-prompt",
             "You are the skill router of a coding agent. You never answer the requests; you only decide which skills to load. Output JSON only."],
            input=ask, capture_output=True, text=True, timeout=600, cwd=cwd,
        )
    body = json.loads(p.stdout)
    text = body["result"]
    picks = json.loads(text[text.find("{"): text.rfind("}") + 1])
    return [picks[str(i)] for i in range(1, len(prompts) + 1)], body.get("total_cost_usd", 0)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--router")
    ap.add_argument("--reps", type=int, default=2)
    ap.add_argument("--out", type=Path, default=Path("evals/results/suite_audit_latest.json"))
    a = ap.parse_args()
    catalog = load_catalog(Path("skills"))
    suite = load_suite(SUITES / "jubstack_v1_triggers.jsonl")
    report: Dict[str, Any] = {"timestamp": datetime.now(timezone.utc).isoformat(), "catalog_size": len(catalog), "chance": round(1 / len(catalog), 3), "lexical": lexical(catalog, suite)}

    if a.router:
        ordinary = load_suite(SUITES / "ordinary_v1.jsonl")
        jobs = []
        for arm in ARMS:
            for name, rows in (("suite", suite), ("ordinary", ordinary)):
                for rep in range(a.reps):
                    order = random.Random(rep).sample(rows, len(rows))
                    jobs += [(arm, name, order[k: k + 20]) for k in range(0, len(order), 20)]
        with ThreadPoolExecutor(6) as pool:
            results = list(pool.map(lambda j: route(a.router, j[0], catalog, [r["prompt"] for r in j[2]]), jobs))
        report["router"] = {"model": a.router, "reps": a.reps, "cost_usd": round(sum(c for _, c in results), 4), "arms": {}}
        for arm in ARMS:
            got = {n: [(r, p) for (ar, nm, rows), (picks, _) in zip(jobs, results) if (ar, nm) == (arm, n) for r, p in zip(rows, picks)] for n in ("suite", "ordinary")}
            pos = [(r, p) for r, p in got["suite"] if r["expected"] != "none"]
            neg = [p for r, p in got["suite"] if r["expected"] == "none"]
            extra = Counter(s for r, p in got["suite"] for s in p if s != r["expected"])
            fired = Counter(s for _, p in got["ordinary"] for s in p)
            report["router"]["arms"][arm] = {
                "top1": round(sum(p[:1] == [r["expected"]] for r, p in pos) / len(pos), 3),
                "none_correct": round(sum(not p for p in neg) / len(neg), 3),
                "extra_skills_per_prompt": round(sum(extra.values()) / len(got["suite"]), 3),
                "extra_by_skill": dict(extra.most_common()),
                "ordinary_fire_rate": round(sum(bool(p) for _, p in got["ordinary"]) / len(got["ordinary"]), 3),
                "ordinary_by_skill": dict(fired.most_common()),
            }
        a.out.write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
