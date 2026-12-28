# Jubstack Evals

Empirical evaluation harness for Jubstack, split into two stages:

1. **Stage 1 — Fast Trigger Geometry & `routing-diff` (`trigger_eval.py`, ~$0.01/run):**
   - Evaluates the full `skills/*/SKILL.md` catalog (+ `none`) in one pinned decision-model call per prompt (`choice` distribution for decision margin & conditional routing entropy $H(S \mid x)$ + independent `boolean` per skill for false-positive leakage + `boolean_collisions` matrix).
   - Supports `--baseline <json>` for a per-case `routing-diff` regression check on shared prompts (flagging unchanged sibling FP spikes `> +3` or margin drops `<= -0.20`).
   - Uses a cross-domain, domain-family-split prompt suite ([suites/jubstack_v1_triggers.jsonl](suites/jubstack_v1_triggers.jsonl)) covering `direct`, `paraphrase` (jargon-free), `confuser` (sibling boundary), and `hard_negative` (keyword trap) slices across `dev` and `ood_heldout` domain families.
2. **Stage 2 — Deterministic Behavioral Lift (`lift_skill_design.py`, `lift_waist_audit.py`):**
   - Paired `(bare vs. length-matched control vs. skill)` runs on the datasets under [`evals/datasets/`](datasets/).
   - `lift_waist_behavior.py` runs attacks against refactored code (`grade_waist_behavior.py --self-test` proves the grader cannot be gamed by keywords). It executes model-written code, sandboxed on macOS; elsewhere use a container and `--unsafe-exec`.
   - `lift_waist_audit.py` and `lift_skill_design.py` are **retracted as evidence of lift**; see [REPORT section 0](REPORT.md).
   - `suite_audit.py` checks whether the trigger suite can still tell good descriptions from bad ones.
   - `lift_ui_craft.py` and `lift_ui_geometry.py` grade rendered pages with Playwright; `node evals/grade_ui_geometry.mjs --self-test` checks the geometry checker itself for $0.
   - Full results, confidence intervals, cost ledger, and honest caveats live in [`evals/REPORT.md`](REPORT.md).

## Quick start

```bash
chmod +x evals/trigger_eval.py
python3 evals/trigger_eval.py --label v1-baseline
```

Reads `AI_GATEWAY_API_KEY` from the environment (or `~/.keys/AI_GATEWAY_API_KEY`), uses zero external dependencies (Python 3.9+ stdlib), writes full details to `evals/results/trigger_eval_latest.json`, and appends summary rows to `evals/results/ledger.jsonl`.
