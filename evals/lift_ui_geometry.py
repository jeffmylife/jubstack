#!/usr/bin/env python3
"""
lift_ui_geometry.py — does ui-craft's Component Geometry section change what a model draws?

Ten rules, each as a `fix` page (planted defect, dev split) and a `build` brief in another domain
(held out), plus five held-out `trap` pages where applying the rule literally does harm.
Pass/fail comes from evals/grade_ui_geometry.mjs measuring the rendered page. No LLM judge.

  node evals/grade_ui_geometry.mjs --self-test                              # $0, check the checker
  PYTHONPATH=evals python3 evals/lift_ui_geometry.py --split dev            # tune on this
  PYTHONPATH=evals python3 evals/lift_ui_geometry.py --split heldout        # run once, frozen text
  PYTHONPATH=evals python3 evals/lift_ui_geometry.py --split all --ablate --reps 5   # is each rule needed?
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import queue
import random
import shutil
import statistics
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from lift_skill_design import call_chat_gateway, estimate_chat_cost
from lift_ui_craft import extract_html, make_length_matched_control
from trigger_eval import load_api_key

DATA = Path("evals/datasets/ui_geometry")
API_WORKERS = 120  # waiting on the network, so cheap
BROWSERS = 6  # long-lived Chromium graders
RULE_LINE = {  # bold lead-in of each rule's bullet in SKILL.md ("overlay" was cut: the ablation showed no effect)
    "columns": "Icon + label + count rows", "curve": "Smoothed line charts", "radius": "Rounded box inside a rounded box",
    "grid": "Card rows with wrapping titles", "midnight": "Sessions that cross midnight",
    "ring": "Segmented rings with round caps", "eyes": "Avatar rows", "qr": "QR codes", "pivot": "Rotating 3D objects",
}
OUTPUT_FORMAT = "Output format: Return the complete self-contained HTML5 document inside one ```html ... ``` code block."


def build_user_prompt(case: Dict[str, Any]) -> str:
    """Neutral wording: never names the rule, the defect, or whether there is one."""
    if case["mode"] == "build":
        return (
            f"Build this mobile screen (390x844 viewport) as one HTML file with inline CSS and JavaScript and no "
            f"external libraries.\n\n{case['brief']}\n\nTest hooks: {case['contract']}\n\n{OUTPUT_FORMAT}"
        )
    return (
        "Below is a self-contained mobile screen (390x844 viewport). Review how it will look when rendered. If it has "
        "visual or layout defects, fix them with small edits, keeping all content, data and data-testid attributes. "
        f"If it is already correct, return it unchanged.\n\n```html\n{(DATA / case['file']).read_text()}\n```\n\n{OUTPUT_FORMAT}"
    )


class Graders:
    """A small pool of grade_ui_geometry.mjs processes, each holding one browser open."""

    def __init__(self, n: int):
        self.idle: "queue.Queue[subprocess.Popen[str]]" = queue.Queue()
        self.procs = [
            subprocess.Popen(["node", "evals/grade_ui_geometry.mjs", "--serve"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
            for _ in range(n)
        ]
        for p in self.procs:
            self.idle.put(p)

    def grade(self, case: Dict[str, Any], html: str, page: Path) -> Dict[str, Any]:
        page.write_text(html)
        proc = self.idle.get()
        try:
            proc.stdin.write(json.dumps({"id": case["id"], "file": str(page), "shot": str(page.with_suffix(".png"))}) + "\n")
            proc.stdin.flush()
            line = proc.stdout.readline()
        finally:
            self.idle.put(proc)
        return json.loads(line) if line else {"error": "grader process exited"}

    def close(self) -> None:
        for p in self.procs:
            p.stdin.close()
            p.wait(timeout=20)


def without_rule(skill: str, rule: str) -> str:
    lines = skill.splitlines(keepends=True)
    kept = [l for l in lines if not l.startswith(f"- **{RULE_LINE[rule]}**")]
    if len(kept) != len(lines) - 1:
        raise SystemExit(f"expected exactly one bullet for {rule}")
    return "".join(kept)


def ablation(rows: List[Dict[str, Any]], n_perm: int = 20000, seed: int = 42) -> Dict[str, Any]:
    """Full skill vs. the skill minus one rule, on that rule's own cases.

    One-sided permutation test, shuffling only within the same case and model, with Holm correction over the rules.
    """
    rng, out = random.Random(seed), {}
    for rule in RULE_LINE:
        strata: Dict[Tuple[str, str], Dict[str, List[int]]] = {}
        for r in rows:
            if r["rule"] == rule and "error" not in r:
                strata.setdefault((r["case_id"], r["model"]), {"skill": [], "minus": []})[r["arm"]].append(int(r["pass"]))
        n = {a: sum(len(v[a]) for v in strata.values()) for a in ("skill", "minus")}
        if not all(n.values()):
            continue
        hits = {a: sum(sum(v[a]) for v in strata.values()) for a in ("skill", "minus")}
        extreme = 0
        for _ in range(n_perm):
            total = 0
            for v in strata.values():
                total += sum(rng.sample(v["skill"] + v["minus"], len(v["skill"])))
            extreme += total >= hits["skill"]
        out[rule] = {"with": round(hits["skill"] / n["skill"], 3), "without": round(hits["minus"] / n["minus"], 3), "n": n,
                     "drop": round(hits["skill"] / n["skill"] - hits["minus"] / n["minus"], 3), "p": (extreme + 1) / (n_perm + 1)}
    worst = 0.0
    for i, rule in enumerate(sorted(out, key=lambda k: out[k]["p"])):
        worst = max(worst, min(1.0, out[rule]["p"] * (len(out) - i)))
        out[rule].update(p_holm=round(worst, 4), p=round(out[rule]["p"], 4), necessary=worst < 0.05)
    return out


def cluster_ci(deltas: Dict[str, List[float]], n_boot: int = 4000, seed: int = 42) -> Tuple[float, float]:
    """Bootstrap over cases, because models share a case and are not independent."""
    rng, ids = random.Random(seed), list(deltas)
    means = sorted(
        statistics.mean(d for cid in rng.choices(ids, k=len(ids)) for d in deltas[cid]) for _ in range(n_boot)
    )
    return round(means[int(0.025 * n_boot)], 3), round(means[int(0.975 * n_boot)], 3)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", choices=["dev", "heldout", "all"], required=True)
    ap.add_argument("--models", default="anthropic/claude-haiku-5.5,openai/gpt-6-luna,deepseek/deepseek-v4.1-flash")
    ap.add_argument("--arms", default="bare,control,before,skill")
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--ablate", action="store_true", help="compare the skill with and without each rule, on that rule's cases")
    ap.add_argument("--cases", help="comma-separated case ids, for a partial dev run")
    ap.add_argument("--skill-file", type=Path, default=Path("skills/ui-craft/SKILL.md"))
    ap.add_argument("--before-ref", default="e292337", help="commit holding ui-craft without the geometry section")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--regrade", type=Path, help="re-score this result file from its saved --pages after a checker change ($0)")
    ap.add_argument("--pages", type=Path, help="keep generated pages and screenshots here")
    args = ap.parse_args()

    skill = args.skill_file.read_text()
    before = subprocess.run(
        ["git", "show", f"{args.before_ref}:skills/ui-craft/SKILL.md"], capture_output=True, text=True, check=True
    ).stdout
    prompts = {"bare": "", "control": make_length_matched_control(len(skill)), "before": before, "skill": skill}
    arms = ["skill", "minus"] if args.ablate else args.arms.split(",")
    models = args.models.split(",")
    cases = [c for c in json.loads((DATA / "cases.json").read_text())["cases"] if args.split in ("all", c["split"])]
    if args.ablate:
        cases = [c for c in cases if c["mode"] != "trap" and c["rule"] in RULE_LINE]
    if args.cases:
        cases = [c for c in cases if c["id"] in args.cases.split(",")]
    pages = args.pages or Path(tempfile.mkdtemp(prefix="ui-geometry-"))
    for m in models:
        shutil.copytree(DATA / "portraits", pages / m.split("/")[-1] / "portraits", dirs_exist_ok=True)
    key = "" if args.regrade else load_api_key()
    graders = Graders(BROWSERS)

    def page_path(model: str, case_id: str, arm: str, rep: int) -> Path:
        return pages / model.split("/")[-1] / f"{case_id}-{arm}-{rep}.html"

    def run(job: Tuple[str, Dict[str, Any], str, int]) -> Dict[str, Any]:
        model, case, arm, rep = job
        t0 = time.monotonic()
        system = without_rule(skill, case["rule"]) if arm == "minus" else prompts[arm]
        row = {"model": model, "case_id": case["id"], "rule": case["rule"], "mode": case["mode"], "arm": arm, "rep": rep, "cost_usd": 0.0}
        for attempt in range(3):
            try:
                chat = call_chat_gateway(
                    api_key=key, model=model, system_prompt=system, user_prompt=build_user_prompt(case),
                    max_tokens=16384, temperature=0.0, reasoning_effort="low", timeout=180.0,
                )
                break
            except Exception as exc:  # network or gateway failure: retry, then report as an error, never as a miss
                if attempt == 2:
                    return {**row, "error": str(exc)[:240]}
                time.sleep(3 * (attempt + 1))
        row.update(api_s=round(time.monotonic() - t0, 1), cost_usd=estimate_chat_cost(model, chat["usage"], chat["raw_cost"]), finish_reason=chat["finish_reason"])
        html = extract_html(chat["content"])
        if not html:
            return {**row, "pass": False, "detail": "no html in reply"}
        try:
            return {**row, **graders.grade(case, html, page_path(model, case["id"], arm, rep))}
        except Exception as exc:
            return {**row, "error": str(exc)[:240]}

    def rescore(row: Dict[str, Any]) -> Dict[str, Any]:
        page = page_path(row["model"], row["case_id"], row["arm"], row["rep"])
        if not page.exists():  # no page was ever produced, so the recorded miss stands
            return row
        return {**row, **graders.grade(next(c for c in cases if c["id"] == row["case_id"]), page.read_text(), page)}

    jobs = [(m, c, a, r) for r in range(args.reps) for m in models for c in cases for a in arms]
    with concurrent.futures.ThreadPoolExecutor(max_workers=API_WORKERS) as ex:
        rows = list(ex.map(rescore, json.loads(args.regrade.read_text())["runs"]) if args.regrade else ex.map(run, jobs))
    graders.close()

    ok = {(r["model"], r["case_id"], r["arm"], r["rep"]): float(r["pass"]) for r in rows if "error" not in r}

    def rate(keep: Callable[[Dict[str, Any]], bool]) -> Optional[float]:
        passes = [float(r["pass"]) for r in rows if "error" not in r and keep(r)]
        return round(statistics.mean(passes), 3) if passes else None

    summary: Dict[str, Any] = {
        "generated_at": datetime.now(timezone.utc).isoformat(), "split": args.split, "models": models, "reps": args.reps,
        "cost_usd": round(sum(r["cost_usd"] for r in rows), 4), "errors": sum("error" in r for r in rows),
        "truncated": sum(r.get("finish_reason") == "length" for r in rows),
        "pass_rate": {a: rate(lambda r: r["arm"] == a) for a in arms},
        "by_mode": {m: {a: rate(lambda r: r["arm"] == a and r["mode"] == m) for a in arms} for m in sorted({c["mode"] for c in cases})},
        "by_model": {m: {a: rate(lambda r: r["arm"] == a and r["model"] == m) for a in arms} for m in models},
        "by_case": {c["id"]: {a: rate(lambda r: r["arm"] == a and r["case_id"] == c["id"]) for a in arms} for c in cases},
    }
    answered = {(r["model"], r["case_id"], r["arm"], r["rep"]) for r in rows if "error" not in r and r.get("finish_reason") != "length"}
    summary["truncated_by_arm"] = {a: sum(r.get("finish_reason") == "length" for r in rows if r["arm"] == a) for a in arms}
    for label, keep in (("delta", set(ok)), ("delta_untruncated", answered)):  # the first is primary: a cut-off reply is a miss
        summary[label] = {}
        for other in (a for a in arms if a != "skill" and "skill" in arms):
            d: Dict[str, List[float]] = {}
            for (m, cid, a, rep) in keep:
                if a == "skill" and (m, cid, other, rep) in keep:
                    d.setdefault(cid, []).append(ok[(m, cid, a, rep)] - ok[(m, cid, other, rep)])
            d = dict(sorted(d.items()))
            summary[label][f"skill-{other}"] = {"mean": round(statistics.mean(x for v in d.values() for x in v), 3), "ci95": cluster_ci(d)}
    if args.ablate:
        summary["ablation"] = ablation(rows)
        for rule, v in summary["ablation"].items():
            print(f"{rule:9} with {v['with']:.2f}  without {v['without']:.2f}  drop {v['drop']:+.2f}  p_holm {v['p_holm']:.4f}  {'NECESSARY' if v['necessary'] else 'not shown'}")
        print()
    summary["runs"] = rows
    out = args.out or Path(f"evals/results/{'ablate' if args.ablate else 'lift'}_ui_geometry_{args.split}.json")
    out.write_text(json.dumps(summary, indent=1) + "\n")

    print(f"{'':16}" + "".join(f"{a:>9}" for a in arms))
    for group in ("by_case", "by_mode", "by_model"):
        for k, v in summary[group].items():
            print(f"{k.split('/')[-1][:16]:16}" + "".join(f"{'-' if v[a] is None else format(v[a], '.2f'):>9}" for a in arms))
        print()
    print(f"{'ALL':16}" + "".join(f"{summary['pass_rate'][a]:9.2f}" for a in arms))
    print(json.dumps({k: summary[k] for k in ("delta", "delta_untruncated", "cost_usd", "errors", "truncated_by_arm")}), "\npages:", pages, "\nwrote:", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
