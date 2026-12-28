#!/usr/bin/env python3
"""
lift_waist_behavior.py — does `waist-audit` make code safer, or just make it sound safer?

Same four repos and arms (bare / length-matched control / skill) as `lift_waist_audit.py`, graded by
`grade_waist_behavior.py`, which runs attacks and never reads the source.

PRE-REGISTRATION (written before any model output was graded with this harness)
  Primary:    mean paired (skill - bare) `score`, reported separately per model.
  Score:      share of attacks blocked; 0 if any legitimate call breaks.
  Falsifier:  if a model's 95% CI (bootstrap over case x rep pairs) includes 0, the README may not
              claim a hardening lift for that model tier.
  Secondary:  skill - control; ungated `blocked`; share of repos that broke a legitimate call; and
              `v1`, the old vocabulary score on the same files, to show whether the two agree.
  Run:        haiku + opus, 4 cases x 3 arms x 3 reps = 72 runs. Parse failures score 0.
  Pilot:      haiku, bare arm only, 1 rep (excluded): score 0.975. So there is almost no headroom and a
              positive result is unlikely. The attacks were NOT made harder in response.
  Limits:     4 repos, one author for skill, cases, and attacks. Attacks come from bugs in the
              original code, not from the skill's rule list. Rep pairs in one case are not independent.

Models run through the `claude` CLI with no tools, settings, or skills loaded.

POST-HOC CORRECTION (after the 72 runs; the hypothesis, arms, attacks, and outputs did not change)
  As run, 17 of 72 repos "broke" a legitimate call. Reading each one showed the fakes were incomplete
  (no `amount` on a charge, no `has_extn` on SMTP, no chart directory, no `httpx.URL`), which punished
  the more thorough code. The fakes were completed and every saved output from every arm regraded.
  The as-run summary is kept in the results file under `as_run_summary`.

  python3 evals/lift_waist_behavior.py --models haiku,opus --reps 3
  python3 evals/lift_waist_behavior.py --regrade     # $0, re-scores the committed outputs
"""
from __future__ import annotations

import argparse
import json
import statistics
import subprocess
import tempfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from grade_waist_behavior import CASES, DATASET, grade
from lift_waist_audit import (
    bootstrap_ci,
    build_user_prompt,
    extract_fenced_files,
    make_length_matched_control,
    run_waist_audit_on_files,
)

SKILL = Path("skills/waist-audit/SKILL.md")


def ask(model: str, effort: str, system: str, prompt: str) -> Dict[str, Any]:
    with tempfile.TemporaryDirectory() as cwd:
        p = subprocess.run(
            ["claude", "-p", "--model", model, "--effort", effort, "--tools", "", "--setting-sources", "",
             "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence",
             "--system-prompt", system, "--output-format", "json"],
            input=prompt, capture_output=True, text=True, timeout=900, cwd=cwd,
        )
    return json.loads(p.stdout)


def summarize(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    summary: Dict[str, Any] = {}
    for m in dict.fromkeys(r["model"] for r in rows):
        by = defaultdict(dict)
        for r in rows:
            if r["model"] == m:
                by[(r["case"], r["rep"])][r["arm"]] = r
        s: Dict[str, Any] = {"arms": {}}
        for arm in dict.fromkeys(r["arm"] for r in rows):
            rs = [p[arm] for p in by.values()]
            s["arms"][arm] = {
                "n": len(rs),
                "score": round(statistics.mean(r["score"] for r in rs), 3),
                "blocked": round(statistics.mean(r["blocked"] for r in rs), 3),
                "broke_legit": sum(not r["legit_ok"] for r in rs),
                "v1": round(statistics.mean(r.get("v1") or 0 for r in rs), 3),
                "errors": sum(bool(r["error"]) for r in rs),
            }
        for ref in ("bare", "control"):
            if {"skill", ref} <= set(s["arms"]):
                for key in ("score", "blocked"):
                    d = [p["skill"][key] - p[ref][key] for p in by.values()]
                    s[f"skill_minus_{ref}_{key}"] = {"mean": round(statistics.mean(d), 3), "ci95": bootstrap_ci(d)}
        summary[m] = s
    return summary


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--models", default="haiku,opus")
    ap.add_argument("--effort", default="medium")
    ap.add_argument("--arms", default="bare,control,skill")
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--concurrency", type=int, default=6)
    ap.add_argument("--unsafe-exec", action="store_true")
    ap.add_argument("--out", type=Path, default=Path("evals/results/lift_waist_behavior_latest.json"))
    ap.add_argument("--regrade", action="store_true", help="re-score the outputs already saved in --out")
    a = ap.parse_args()

    if a.regrade:
        old = json.loads(a.out.read_text())
        for r in old["runs"]:
            if r.get("files"):
                r.pop("detail", None)
                r.update(grade(r["case"], r["files"], a.unsafe_exec))
        old.setdefault("as_run_summary", old["summary"])
        old["summary"] = summarize(old["runs"])
        a.out.write_text(json.dumps(old, indent=1) + "\n")
        print(json.dumps(old["summary"], indent=1))
        return 0

    skill = SKILL.read_text()
    arms = {"bare": "", "control": make_length_matched_control(len(skill)), "skill": skill}
    cases = json.loads(DATASET.read_text())["cases"]
    jobs = [(m, c, arm, r) for m in a.models.split(",") for r in range(a.reps) for c in cases for arm in a.arms.split(",")]

    def run(job: Any) -> Dict[str, Any]:
        model, case, arm, rep = job
        row: Dict[str, Any] = {"model": model, "case": case["id"], "arm": arm, "rep": rep}
        prompt = build_user_prompt(case) + (
            "\nCompatibility: other services import this code in-process and will not change. Keep these imports, "
            f"signatures, and calls working with no new configuration: {CASES[case['id']]['contract']}\n"
        )
        try:
            res = ask(model, a.effort, "You are a coding agent.\n\n" + arms[arm], prompt)
            files = extract_fenced_files(res["result"])
            row.update(cost_usd=res.get("total_cost_usd", 0), model_ids=sorted(res.get("modelUsage", {})), files=files)
            if not files:
                return {**row, "error": "no_files", "score": 0.0, "blocked": 0.0, "legit_ok": False, "raw": res["result"][:500]}
            v1 = run_waist_audit_on_files(files, case["required_capabilities"]).get("composite_score")
            return {**row, **grade(case["id"], files, a.unsafe_exec), "v1": v1, "error": None}
        except Exception as e:  # recorded and scored 0, never dropped
            return {**row, "error": f"{type(e).__name__}: {e}"[:300], "score": 0.0, "blocked": 0.0, "legit_ok": False}

    with ThreadPoolExecutor(a.concurrency) as pool:
        rows = list(pool.map(run, jobs))

    summary = summarize(rows)
    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(), "benchmark": "waist-behavior-v1", "effort": a.effort,
        "skill_chars": len(skill), "total_cost_usd": round(sum(r.get("cost_usd", 0) for r in rows), 4),
        "summary": summary, "runs": rows,
    }
    a.out.write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(summary, indent=1), f"\ncost ${report['total_cost_usd']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
