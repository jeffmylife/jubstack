# Jubstack

**A small, opinionated, empirically tested pack of [Agent Skills](https://agentskills.io) — inspired by `pstack`.**

Most agent skill repos are giant folders of unmeasured prompt essays written for last year's models. Jubstack is **17 first-party skills** built around one simple thesis, stripped of personal or harness lock-in, and checked against adversarial, zero-LLM-judge code graders instead of vibes.

```bash
# Install everything (Claude Code, Codex, T3 Code, Cursor, Gemini CLI, OpenCode, Antigravity)
npx skills add jeffmylife/jubstack

# Or grab just one skill
npx skills add jeffmylife/jubstack --skill ui-craft
```

<details>
<summary>Claude Code Plugin Marketplace install</summary>

```text
/plugin marketplace add jeffmylife/jubstack
/plugin install jubstack@jeffmylife
```

</details>

---

## The Big Idea: Soft Above, Hard Below

Models get dramatically smarter every six months. Hand-coded checklists, rigid workflow builders, and 20-tool CRUD wrappers don't — they freeze yesterday's workarounds in place and often **hurt** frontier models once bare competence crosses ~80%.

Jubstack is built around a cleaner split: **keep judgment soft, and put every real guarantee at a narrow waist.** Let the model decide what matters and write fluid behavior above the line; enforce credentials, side effects, UI rendering physics, and tests below the line with deterministic tools that never depend on a prompt behaving politely.

![Jubstack Mental Model: Soft Above, Hard Below](assets/figures/01-mental-model.svg)

Every skill in this repo obeys four simple rules:
1. **Write the diff over the bare model.** If a frontier model already does it unprompted, delete it.
2. **Short, declarative triggers (`<= 200` chars).** Imperative shouting (`MUST`, `ALWAYS`, `NEVER`) degrades strict routers and multiplies false positives.
3. **Ship deterministic tools where prose guesses.** `waist-audit` bundles a zero-dependency AST + Semgrep analyzer; `ui-craft` bundles a Playwright pixel/DOM physics sensor.
4. **First-party only.** Everything in `skills/` is authored and tested here; great third-party skills stay upstream.

---

## 1. Skills Are Semantic Triggers (Not Documentation)

A skill's `(name, description)` isn't a README blurb — it's a routing surface competing against every sibling in your catalog. You can hit 98%+ single-winner accuracy and still have **"magnetic" skills** that fire independently on half of unrelated prompts.

Instead of tuning descriptions by intuition, we score the catalog with a fast System-One decision model (`typesafe-ai/jev-1.14.0`) using **two probes in one call**: single-winner `choice` entropy $H(S \mid x)$ plus an independent `boolean` check per skill. The figure is the last committed run: 12 skills, 84 prompts, `$0.0064`. The current 17-skill catalog has not been re-run with Jev.

![Stage-1 Trigger Geometry, 12-skill catalog](assets/figures/02-trigger-geometry.svg)

On the first pass, `bitter-lesson`, `zoom-out`, and `stress-test` looked fine on Top-1 (`choice`), yet the `boolean` probe caught them firing on **36–39 out of 64** unrelated prompts. Tightening their scope using *only* `dev` diagnostics cut that by **62–86%** while keeping OOD Top-1 at **97.7%**.

**Don't read too much into 97.7%.** We audited the suite itself ([`suite_audit.py`](evals/suite_audit.py), 17 skills):

| Router | Top-1 on the suite | Fires on everyday prompts |
| --- | ---: | ---: |
| Chance | 6% | |
| Bag of words, no understanding | 73% | |
| Claude Haiku 5.5, skill names only | 83% | 39% |
| Claude Haiku 5.5, full descriptions | 99% | 11% |

The suite is too easy to tell a good description from a slightly better one, so we treat it as a smoke test for collisions and don't tune against it. The last column uses 122 everyday prompts written by a model that never saw the catalog, and it is the more useful number.

---

## 2. What Survives Adversarial Grading

Clean routing means nothing if the skill body doesn't move behavior — and a deterministic grader can still fool you if it rewards vocabulary instead of outcomes. Before we trust a behavioral grader, it has to pass four anti-Goodhart checks (enforced in CI for `waist-audit`):

1. Doing nothing scores near zero.
2. Stuffing the skill's vocabulary gains nothing.
3. A real fix using none of the skill's vocabulary scores 100%.
4. Refusing everything scores zero.

When a bare model is already near 100%, we report the ceiling instead of making the test harder until the skill wins. Where the current evidence lands (full tables, 95% CIs, and methodology in [`evals/REPORT.md`](evals/REPORT.md)):

- **`ui-craft` (component geometry):** Verified lift on small models — rendered-page defect repairs rose from **37% → 88%** (`claude-sonnet-5.6` passed 100% bare). Page-level metric gains (`+0.327`) measure adherence to the skill's stated thresholds rather than human preference.
- **`entropy-sweep`:** The multi-model workflow beat bare (`+0.074`); the skill as a single prompt did not.
- **`waist-audit` & `skill-design` (retracted):** Two earlier headline graders failed our December 2026 anti-Goodhart audit and were retracted. The original `waist-audit` grader rewarded skill vocabulary and path names (`0.77` on unfixed code); under a replacement attack-execution grader ([`grade_waist_behavior.py`](evals/grade_waist_behavior.py)), bare Haiku and Opus already block **98–99%** on those 4 small repos (`+0.017` / `+0.008`, CIs touch 0; large-repo audits and the bundled analyzer remain untested). The original `skill-design` gain came from a `<= 200`-char rule only the skill arm saw (`−0.008` on routing alone).
- **Fluid judgment skills:** Most "Fluid Above" skills (`zoom-out`, `stress-test`, `via-negativa`, `antifragile`, etc.) are intentionally unbenchmarked rather than forced onto synthetic proxies.

---

## 3. Teaching Agents to See UI Without Guessing

Ask a coding agent to "clean up a busy UI" and it usually guesses wrong — either deleting real filters to look minimalist, dissolving cards into floaty lines, or bleaching crisp dark headers into pale gray mush.

`ui-craft` replaces vibes with **Playwright pixel + DOM perception physics** calibrated on **61 real, sophisticated web apps** (`1440×900@1x`): 27 admired apps (GitHub PR, TradingView, Grafana, Vega, Plausible), 26 legacy enterprise workbenches (Bugzilla, Gerrit, Swagger, Jira), and 8 complex AI builds.

![UI Craft Empirical Perception Physics across 61 real web apps](assets/figures/04-ui-craft-calibration.svg)

Look at the scatter above and the pattern jumps right off the screen:
- **AI builds shout in bold:** median `boldShare` is **30.4%** vs. **8.3%** on admired apps (nearly 4× louder!).
- **Legacy enterprise tools trap you in border cages:** median `pxCageEnergy` is **29.2** vs. **16.5** on admired apps.
- **Anti-Goodhart rollback vetoes:** `88.9%` of admired complex apps get `STOP` or `POLISH` (zero edits!). When an operator *does* fire, `compare` exits `2` (`ROLLBACK`) if the agent deletes a control, breaks card closure, bleaches semantic badges/headers, or introduces a P0 contrast/focus/touch bug.

Some defects are too local for page-level metrics: a chart curve that peaks above any reading, ring segments whose round caps close the gaps, prices that drift when a title wraps. `ui-craft` also carries **nine component-geometry rules**, adapted from [a post by @jaimintf](https://x.com/jaimintf/status/2136486360114659450) and tested on rendered pages. Each survived an ablation: delete it and small models get worse. Small models repaired **88%** of planted defects with the skill vs. **37%** without. Building from scratch, the gain was smaller (**84%** vs. **68%**), and a frontier model needed no help at all ([details](evals/REPORT.md)).

---

## 4. Breaking Mode Collapse With a Calibrated Sensor

Ask three frontier models for distinct architectures and they frequently return the **same underlying mechanism wearing three different names**. Text embeddings and lexical metrics can't catch that — paraphrases, CSS reskins, and code wrappers look distant in vector space (`0.55–0.62` AUC; embeddings actually **invert to `0.12` AUC on code**).

`entropy-sweep` pairs isolated multi-family councils (`Claude`, `GPT`, `Gemini`) with a pinned System-One structural collapse sensor (`typesafe-ai/jev-1.16.0`, `~$0.0004`/audit) that checks every pair for copies (*same mechanism underneath?*) plus a `$0` whole-set `shared_framing` probe for **Type-2 neighboring clichés** (distinct mechanisms trapped inside one unchallenged assumption).

![Entropy Sweep: Type-1 Clones, Type-2 Neighboring Clichés, and Blind OOD Validation](assets/figures/05-entropy-sweep.svg)

- **Zero-edit restraint on good sets:** When `max_collision < 0.805`, the gate returns **`STOP`** and makes zero edits (`100%` clean restraint vs. `61%` bare; `0/8` false alarms on `reference-32`).
- **Targeted Anchor Inversion (`≤ 2` rounds):** When pairs collide (`≥ 0.805`), name and ban the shared assumption — with an honest escape valve so strong consensus survives while harvesting surgical upgrades from real rivals.
- **Type-2 neighboring-cliché telemetry (`$0` extra tokens):** On **24 blind OOD cases** authored by Opus 5.6 + GPT-6.3 Astra ([`entropy_sweep_type2_ood.json`](evals/datasets/entropy_sweep_type2_ood.json)), our best dev anchor heuristics collapsed (`1.000 → 0.753` / `0.984 → 0.642` AUC) and were cut, while `shared_framing` held at **`0.965` AUC** (`0/12` false alarms). Because the pre-registered `0.85` gate caught `4/12`, it ships strictly as a non-gating `framing_warning` (`≥ 0.70`, `10/12` seen afterward) — full 24-dot breakdown in [`evals/REPORT.md`](evals/REPORT.md) (Fig 06).
- **Plain-English North-Star split:** Walk one concrete example across the un-averaged survivors and separate what to *steal now* from rival bets to *park later* (mixed-model council cut UI reskin alarms from `14.6%` bare to **`0.0%`**).

---

## The 17 Skills

| Skill | Layer | Lines | Bundled Tools | What it owns |
| --- | --- | ---: | --- | --- |
| [`antifragile`](skills/antifragile/SKILL.md) | Fluid Above | 42 | — | Convexity under volatility, shocks, and AI leaps: same-mean payoff test, existential-ruin guard, conditional 4-world table, barbell/reversibility splits. |
| [`via-negativa`](skills/via-negativa/SKILL.md) | Fluid Above | 38 | — | Best-possible-world subtraction across product, UX, API surfaces, and workflows — delete additive speculation/scars while protecting hard waists and deep primitives. |
| [`bitter-lesson`](skills/bitter-lesson/SKILL.md) | Fluid Above | 37 | — | Scaling-with-models lens for harnesses, tools, workflows, and AI product/UX; ablate decaying shims. |
| [`code-craft`](skills/code-craft/SKILL.md) | Fluid Above | 46 | — | Behavior-preserving code craft & de-slop pass: single-owner state, deep modules, strong types, pure cores, and honest before/after verification. |
| [`entropy-sweep`](skills/entropy-sweep/SKILL.md) | Narrow Waist | 56 | `entropy_sweep.py` | Calibrated `typesafe-ai/jev-1.16.0` structural collapse sensor (`STOP` gate + culprit ranker) with heterogeneous Council & anchor-inversion operators. |
| [`zoom-out`](skills/zoom-out/SKILL.md) | Fluid Above | 18 | — | Reframe a recurring bug, tactical patch, or overfit repo/schema/skill artifact across sibling cases and pitch a clean-slate rethink. |
| [`stress-test`](skills/stress-test/SKILL.md) | Fluid Above | 32 | — | Vet early product/business bets before building: rank weakest assumptions, generate alternative wedges, design the cheapest falsifier. |
| [`llm-wiki`](skills/llm-wiki/SKILL.md) | Fluid Above | 31 | — | Compounding repo wiki separating immutable `raw/` sources from wikilinked `wiki/` synthesis, `index.md`, and `log.md`. |
| [`runtime-ontology`](skills/runtime-ontology/SKILL.md) | Narrow Waist | 85 | `ro.sh` | Compile disposable Parquet/DuckDB tables and mini-graphs over messy unstructured files on demand (`Define → Read → Extract → Count/Graph → Verify`). |
| [`narrow-waist`](skills/narrow-waist/SKILL.md) | Narrow Waist | 46 | — | Design-time late-bound AI runtimes: three Rice capability tiers, one governed door, decidable policy-as-data, computed views. |
| [`waist-audit`](skills/waist-audit/SKILL.md) | Narrow Waist | 71 | `waist_audit.py`, `rules.yaml` | Audit & refactor existing agent repos/SDKs for boundary leaks, ambient secrets, fail-open gates, and frozen tools (`WAIST-01..08`). |
| [`ui-craft`](skills/ui-craft/SKILL.md) | Narrow Waist | 84 | `ui-craft.mjs`, `probe-ui.mjs`, `reference-61.json` | Playwright pixel/DOM UI audit, selector culprit localizer, and hard anti-Goodhart rollback vetoes calibrated on 61 apps. |
| [`decision-models`](skills/decision-models/SKILL.md) | Narrow Waist | 36 | — | Refactor brittle heuristics or slow LLM loops into sub-second parallel System-One (`choice`/`boolean`/`score`) + code veto + cheap LLM workflows. |
| [`skill-design`](skills/skill-design/SKILL.md) | Empirical Proof | 49 | — | Author, ablate, and benchmark `SKILL.md` bodies and triggers: Announce-or-Hoist disclosure, structural pruning, routing entropy, and lift. |
| [`experiments`](skills/experiments/SKILL.md) | Empirical Proof | 32 | — | Pre-registration, matched controls, OOD splits, paired CIs, headroom capture, and raw-output truncation/leakage audits. |
| [`cold-jury`](skills/cold-jury/SKILL.md) | Empirical Proof | 39 | — | Context-isolated, multi-model adversarial reviews stripped of author framing and reconciled on falsifiable counterexamples while defending core vision against reviewer overreach. |
| [`verifier-loop`](skills/verifier-loop/SKILL.md) | Empirical Proof | 27 | — | Autonomous build loops with immutable conformance oracles, differential/property tests, mutation gates, and fresh-context passes. |

---

## Reproducing the Numbers & Figures

Most results can be reproduced from source. For `entropy-sweep`, the `reference-32` dataset and earlier runner are not in this repo (treat those Phase 1–3 numbers as reported), while the 24-case blind Type-2 OOD dataset ([`entropy_sweep_type2_ood.json`](evals/datasets/entropy_sweep_type2_ood.json)) and scored results ([`type2_ood_latest.json`](evals/results/type2_ood_latest.json)) are committed here.

```bash
# 1. Validate all 17 skills, manifests, and bundled tools ($0)
python3 scripts/validate.py

# 2. Re-run Stage-1 trigger geometry across all 17 skills (~$0.01, needs AI_GATEWAY_API_KEY)
python3 evals/trigger_eval.py --label reproduce

# 3. Check the graders and the trigger suite ($0)
python3 evals/grade_waist_behavior.py --self-test
python3 evals/suite_audit.py

# 4. Re-run behavioral benchmarks
PYTHONPATH=evals python3 evals/lift_waist_behavior.py --regrade   # $0, re-scores saved outputs
PYTHONPATH=evals python3 evals/lift_waist_behavior.py             # ~$7, uses the claude CLI
PYTHONPATH=evals python3 evals/lift_ui_craft.py
PYTHONPATH=evals python3 evals/lift_ui_geometry.py --split all

# 5. Regenerate the README figures ($0)
python3 scripts/generate_figures.py
```

## Pairs Well With

Rather than vendoring third-party skills, install complementary upstream packs directly:

```bash
# Interactive decision-tree grilling before locking a plan
npx skills add mattpocock/skills --skill grill-me
```

## License

[MIT](LICENSE)
