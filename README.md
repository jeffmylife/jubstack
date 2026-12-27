# Jubstack

**A small, opinionated, empirically tested pack of [Agent Skills](https://agentskills.io) — inspired by `pstack`.**

Most agent skill repos are giant folders of unmeasured prompt essays written for last year's models. Jubstack is the opposite: **16 first-party skills** built around one simple thesis, stripped of personal or harness lock-in, and checked with deterministic code graders instead of vibes.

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

Instead of tuning descriptions by intuition, we score all 12 skills across 84 cross-domain prompts (`dev` + untouched `ood_heldout`) using a fast System-One decision model (`typesafe-ai/jev-1.14.0`) with **two probes in one call**: single-winner `choice` entropy $H(S \mid x)$ plus 12 independent `boolean` checks. One full catalog audit takes ~200 ms per prompt and costs **less than a penny (`$0.0064`)**.

![Stage-1 Trigger Geometry across all 12 Jubstack skills](assets/figures/02-trigger-geometry.svg)

On the first pass, `bitter-lesson`, `zoom-out`, and `stress-test` looked fine on Top-1 (`choice`), yet the independent `boolean` probe caught them firing on **36–39 out of 64** unrelated prompts. Tightening their scope boundaries using *only* `dev` diagnostics cut those false activations by **62–86%** while keeping OOD Top-1 at **97.7%** (`H(S|X) = 0.099` bits, `I(X;S) = 3.57` bits).

---

## 2. Do the Skills Actually Beat the Bare Model?

Clean routing means nothing if the skill body doesn't move behavior. So we test skills with **three paired arms** on committed, cross-domain datasets:

1. **`bare`** — just the model and the task.
2. **`length-matched control`** — generic "be thorough and careful" prose with the exact same character count (kills the *"more tokens = better"* placebo).
3. **`skill`** — the Jubstack `SKILL.md`.

Zero LLM judges. Every score below comes from deterministic code (`waist_audit.py` + AST invariants, hidden held-out Jev routing + hygiene checks, or Playwright DOM/pixel capability & restraint grading):

![Stage-2 Deterministic Behavioral Lift on waist-audit, skill-design, and ui-craft](assets/figures/03-behavioral-lift.svg)

Three fun takeaways from running the actual numbers (full tables, 95% CIs, and caveats in [`evals/REPORT.md`](evals/REPORT.md)):
- **Generic advice lost to bare in all three benchmarks:** Adding 7,000–8,200 characters of generic security, skill-writing, or UI-polish advice scored *below* the bare model every time (`0.29` vs. `0.35` on `waist-audit`; `0.38` vs. `0.49` on `ui-craft`, where generic polish pushed messy `boldShare` *up* from `44.7%` to `68.7%`).
- **Concrete narrow-waist rules double hard guarantees:** Loading `waist-audit` roughly doubled composite scores across all three model families (`+0.350` vs. bare, `+0.405` vs. control) and reached **`EHS = 0` on 58% of runs** (`0%` bare/control). On `skill-design`, every model hit `100%` `<=200c` hygiene (`39% → 100%`), with the honest caveat that `gpt-6.2-sol` dipped `-0.011` vs. bare when already compact at `152c`.
- **Two exact CSS rules quadrupled `ui-craft` lift:** Stating the concrete sensor thresholds directly (`font-weight: 400–500` `< 600` vs. `600–700` headings only; strip outer `border`/`shadow`/`background` on box-in-box wrappers instead of fading them) jumped one-shot `ui-craft` lift from `+0.071` to **`+0.327` vs. bare** (`+0.444` vs. control, `wrapOk: 0% → 83%`, clean restraint `0.85`).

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

## The 16 Skills

| Skill | Layer | Lines | Bundled Tools | What it owns |
| --- | --- | ---: | --- | --- |
| [`antifragile`](skills/antifragile/SKILL.md) | Fluid Above | 45 | — | Convexity under volatility, shocks, and AI leaps: same-mean payoff test, existential-ruin guard, conditional 4-world table, barbell/reversibility splits. |
| [`via-negativa`](skills/via-negativa/SKILL.md) | Fluid Above | 41 | — | Best-possible-world subtraction across product, UX, API surfaces, and workflows — delete additive speculation/scars while protecting hard waists and deep primitives. |
| [`bitter-lesson`](skills/bitter-lesson/SKILL.md) | Fluid Above | 37 | — | Scaling-with-models lens for harnesses, tools, workflows, and AI product/UX; ablate decaying shims. |
| [`code-craft`](skills/code-craft/SKILL.md) | Fluid Above | 69 | — | Behavior-preserving architectural polish: strong types, pure `*Policy.ts` seams, monolith splits, dead-abstraction pruning, and a before/after craft showcase. |
| [`entropy-sweep`](skills/entropy-sweep/SKILL.md) | Narrow Waist | 49 | `entropy_sweep.py` | Calibrated `typesafe-ai/jev-1.16.0` structural collapse sensor (`STOP` gate + culprit ranker) with heterogeneous Council & anchor-inversion operators. |
| [`zoom-out`](skills/zoom-out/SKILL.md) | Fluid Above | 18 | — | Reframe a recurring bug, tactical patch, or overfit repo/schema/skill artifact across sibling cases and pitch a clean-slate rethink. |
| [`stress-test`](skills/stress-test/SKILL.md) | Fluid Above | 32 | — | Vet early product/business bets before building: rank weakest assumptions, generate alternative wedges, design the cheapest falsifier. |
| [`llm-wiki`](skills/llm-wiki/SKILL.md) | Fluid Above | 31 | — | Compounding repo wiki separating immutable `raw/` sources from wikilinked `wiki/` synthesis, `index.md`, and `log.md`. |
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

Everything in this repo — validations, trigger geometry, lift benchmarks, and all four SVGs above — is reproducible from source:

```bash
# 1. Validate all 16 skills, manifests, and bundled tools ($0)
python3 scripts/validate.py

# 2. Re-run Stage-1 trigger geometry across all 16 skills (~$0.01, needs AI_GATEWAY_API_KEY)
python3 evals/trigger_eval.py --label reproduce

# 3. Re-run Stage-2 deterministic lift benchmarks (~$0.22–$0.26 each)
PYTHONPATH=evals python3 evals/lift_waist_audit.py
PYTHONPATH=evals python3 evals/lift_skill_design.py
PYTHONPATH=evals python3 evals/lift_ui_craft.py

# 4. Regenerate all four README SVG figures from evals/results/ + reference-61.json ($0)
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
