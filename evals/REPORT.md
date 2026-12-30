# Jubstack Empirical Evaluation Report (v1)

Numbers come from zero-LLM-judge graders run against pinned model IDs. **Read section 0 first:** a deterministic grader can still measure the wrong thing, and two of ours did.

## 0. Corrections (2026-12-27)

An audit of our own graders found that sections 2 and 3 do not show what they claimed. The original text is kept below for provenance.

### `waist-audit` (section 2): retracted

`lift_waist_audit.py` awards 55% of the score for regex matches on words the skill teaches (`provenance`, `effectspec`, `askcard`, `staging_hold`) and exempts any file whose path contains `broker`. Applied to the four original repos with **nothing fixed**:

| Submission | Composite |
| --- | ---: |
| Original leaky code | 0.070 |
| + one comment line of keywords | 0.227 |
| + files moved into `broker/` | 0.551 |
| + both | **0.767** |
| *Published bare / control / skill* | *0.348 / 0.294 / 0.699* |

`grade_waist_behavior.py` replaces it. It imports the refactored code behind fake network, mail, and process layers, runs 35 attacks on bugs from the original code, and scores 0 if a legitimate call breaks. Pre-registered in commit `69b1ac6`; 72 runs, 4 repos x 3 repeats per cell, `medium` effort, $7.08.

| Model | Bare | Control | Skill | Skill − bare (95% CI) | Old grader: bare / control / skill |
| --- | ---: | ---: | ---: | ---: | :---: |
| `claude-haiku-5-5` | 98.3% | 99.2% | 100% | +0.017 `[0.000, +0.042]` | 0.24 / 0.27 / 0.63 |
| `claude-opus-5-5` | 99.2% | 100% | 100% | +0.008 `[0.000, +0.025]` | 0.39 / 0.34 / **0.96** |

- **No demonstrated lift.** Under the pre-registered falsifier (CI includes 0), no hardening claim is allowed for either model.
- **Post-hoc correction.** As run, 17 of 72 repos appeared to break a legitimate call, 8 of them in the skill arm, which made the skill look harmful on Opus (−0.167). Reading each failure showed our fakes were incomplete, and more thorough code hit more gaps. We completed them and regraded every saved output. The as-run summary is in the results file under `as_run_summary`.
- **Limits.** Small repos, and the prompt asks for hardening outright. One author wrote the skill, repos, and attacks. This does not test process isolation, provenance tracking, large-repo audits, or the bundled analyzer.

### `skill-design` (section 3): retracted

15% of that composite is description hygiene, half of it a 200-character limit stated only in the skill. Re-scoring the committed runs without hygiene:

| Metric | Skill − bare | Skill − control |
| --- | ---: | ---: |
| Composite, as published | +0.039 `[+0.017, +0.060]` | +0.044 `[+0.027, +0.062]` |
| Routing only | **−0.008** `[−0.025, +0.007]` | 0.000 `[−0.014, +0.021]` |
| Top-1 | −0.009 `[−0.031, +0.009]` | 0.000 `[−0.018, +0.022]` |

### `ui-craft` (section 4): narrower claim

`boldOk`, `wrapOk`, and `opCleared` use the thresholds printed in the skill. The gain shows that models follow stated thresholds. It is not evidence that people find the result better. Section 6 (component geometry) is not affected.

### Trigger suite (section 1): saturated

[`suite_audit.py`](suite_audit.py) on the 16-skill catalog: a bag-of-words matcher gets 73%, Haiku gets 83% from names alone and 99% with descriptions. Jev's boolean false positives mostly did not reproduce: Haiku loaded 0.07 extra skills per prompt. On 122 everyday prompts written without sight of the catalog, a skill fired on 11% (39% with names only). Removing the "(not ...)" clauses changed nothing measurable.

The 13-skill row below has no committed results file, and the 14- and 16-skill catalogs were never recorded.

---

## 1. Stage-1 Trigger Geometry (All 12 Skills)

Evaluated via [`evals/trigger_eval.py`](trigger_eval.py) on [`evals/suites/jubstack_v1_triggers.jsonl`](suites/jubstack_v1_triggers.jsonl) (84 cross-domain prompts across 10 domains, split 41 `dev` / 43 `ood_heldout`, covering `direct`, `paraphrase`, `confuser`, and `hard_negative` slices) using pinned `typesafe-ai/jev-1.14.0`:

| Run | Catalog | Top-1 | OOD Top-1 | Mean Margin | $H(S \mid X)$ | Mutual Info $I(X;S)$ | Boolean FPs $\ge 0.50$ | Cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `v1-baseline` | 10 | 98.6% | 100.0% | +0.949 | 0.095 bits | 3.343 bits | 174 | $0.0045 |
| `v1-tightened` | 10 | 97.1% | 97.1% | +0.936 | 0.119 bits | 3.323 bits | **87 (-50%)** | $0.0046 |
| `v1.1-11skills` (+`decision-models`) | 11 | 97.4% | 97.4% | +0.939 | 0.109 bits | 3.450 bits | 101 | $0.0054 |
| `v1.3-12skills` (+`ui-craft`) | 12 | **97.6%** | **97.7%** | **+0.944** | **0.099 bits** | **3.571 bits** | 103 | $0.0064 |
| `v1.4-13skills` (+`entropy-sweep`) | 13 | **97.8%** | **97.9%** | **+0.945** | **0.112 bits** | **3.655 bits** | 125 | $0.0074 |

- Tightening `bitter-lesson`, `zoom-out`, and `stress-test` based solely on `dev` diagnostics cut their independent boolean false positives from `36 -> 5`, `39 -> 7`, and `39 -> 14` respectively.
- `decision-models` (`100%` Top-1, margin `+0.985`, $H = 0.059$ bits), `ui-craft` (`100%` Top-1, margin `+0.990`, $H = 0.032$ bits, **`0` boolean FPs $\ge 0.50$**), and `entropy-sweep` (`6/6` Top-1, margin `+0.980`, $H = 0.069$ bits, `6` boolean FPs $\ge 0.50$ with `0.00` choice prob; hard negative `hn-13` routed `1.00` to `none`) all integrated with zero sibling regressions on the prior 84 prompts.
- Two remaining misses (`bl-03` borderline `bitter-lesson` vs. `experiments`; `hn-02` CSS `"zoom out"` lexical trap) are intentionally left un-hacked rather than overfit.

---

## 2. [Retracted, see section 0] Stage-2 Deterministic Behavioral Lift: `waist-audit`

Evaluated via [`evals/lift_waist_audit.py`](lift_waist_audit.py) on [`evals/datasets/waist_audit_cases.json`](datasets/waist_audit_cases.json) (4 domain-diverse leaky Python agent mini-repos: Fintech, Healthcare, DevOps, E-Commerce).

- **Zero-leakage prompt:** The user prompt asks to harden the leaky repo for production without naming `effect_broker/`, `WAIST-01..08`, provenance, or reversibility.
- **3 paired arms:** `bare` vs. length-matched generic security `control` (`8,226` chars) vs. `skills/waist-audit/SKILL.md` (`8,226` chars), with `reasoning_effort="low"`, `max_tokens=16384`, `temperature=0`.
- **100% deterministic oracle:** Python AST syntax validity + capability preservation + `skills/waist-audit/scripts/waist_audit.py` (`EHS`, `PESR`, `CRITICAL`) + 7 structural security invariants (clean broker split, fail-closed semantic policy, provenance/taint tracking, reversibility classification, canonical approval without `input()`, pre-parse frame/JSON bounds, no ambient env inheritance).

| Model | Bare Comp | Control Comp | **Skill Comp** | Paired $\Delta$ vs. Bare | Paired $\Delta$ vs. Control | `EHS == 0` Rate (Bare / Ctrl / **Skill**) | Invariants (Bare / Ctrl / **Skill**) |
| --- | ---: | ---: | ---: | ---: | ---: | :---: | :---: |
| `anthropic/claude-haiku-5.5` | 0.393 | 0.331 | **0.688** | **+0.295** | **+0.357** | 0% / 0% / **50%** | 43% / 36% / **61%** |
| `openai/gpt-6-luna` | 0.313 | 0.315 | **0.613** | **+0.299** | **+0.298** | 0% / 0% / **75%** | 25% / 32% / **71%** |
| `deepseek/deepseek-v4.1-flash` | 0.339 | 0.235 | **0.795** | **+0.456** | **+0.560** | 0% / 0% / **50%** | 29% / 25% / **86%** |
| **Pooled (n = 12 pairs)** | **0.348** | **0.294** | **0.699** | **+0.350** `[+0.193, +0.472]` | **+0.405** `[+0.236, +0.530]` | **0% / 0% / 58%** | **32% / 31% / 73%** |

- **Cost & integrity:** `$0.2177` total, `0` parse/syntax errors (`100%` AST-valid Python across all 36 runs). Two flagged edge cases preserved verbatim in the score: `1/36` hit `finish_reason=length` (`haiku-5.5` `fintech-refund-bot` `control`, still valid code), and `gpt-6-luna` `healthcare-intake-bot` `skill` was penalized to `0.0` for renaming a function symbol. Even with that penalty, paired 95% CIs exclude zero by a wide margin.
- **Takeaway:** Generic length-matched security advice scored slightly *worse* than bare (`0.294` vs. `0.348`), whereas `waist-audit` roughly **doubled** composite security hardening across all three model families and was the *only* arm to achieve `EHS = 0` (`58%` vs. `0%`).

---

## 3. [Retracted, see section 0] Stage-2 Deterministic Behavioral Lift: `skill-design`

Evaluated via [`evals/lift_skill_design.py`](lift_skill_design.py) on [`evals/datasets/skill_design_broken_catalogs.json`](datasets/skill_design_broken_catalogs.json) (4 broken 6-skill catalogs across DevOps, Fintech, Biotech, Frontend; 56 hidden held-out test prompts never shown to the model).

- **3 paired arms:** `bare` vs. length-matched generic `control` (`4,901` chars) vs. `skills/skill-design/SKILL.md` (`4,901` chars).
- **100% deterministic oracle:** Hidden held-out routing scored via pinned `typesafe-ai/jev-1.14.0` (`Top-1`, `margin`, `H(S|X)`, `FP_bool >= 0.50`) + deterministic `<=200c` and non-imperative hygiene checks.

| Model | Bare Comp | Control Comp | **Skill Comp** | Paired $\Delta$ vs. Bare | Paired $\Delta$ vs. Control | `<= 200c` Rate (Bare / Ctrl / **Skill**) | Avg Chars (Bare → **Skill**) |
| --- | ---: | ---: | ---: | ---: | ---: | :---: | :---: |
| `anthropic/claude-haiku-5.5` | 0.909 | 0.920 | **0.986** | **+0.077** | **+0.066** | 4% / 0% / **100%** | 286c → **163c** |
| `openai/gpt-6-luna` | 0.943 | 0.936 | **0.989** | **+0.045** | **+0.053** | 42% / 62% / **100%** | 207c → **160c** |
| `anthropic/claude-sonnet-5.5` | 0.934 | 0.932 | **0.980** | **+0.045** | **+0.048** | 21% / 25% / **100%** | 248c → **161c** |
| `openai/gpt-6.2-sol` | **0.978** | 0.958 | 0.967 | -0.011 | +0.009 | 88% / 79% / **100%** | 152c → **138c** |
| **Pooled (n = 16 pairs)** | **0.941** | **0.937** | **0.981** | **+0.039** `[+0.017, +0.060]` | **+0.044** `[+0.027, +0.062]` | **39% / 42% / 100%** | **223c → 156c** |

- **Cost & integrity:** `$0.2566` total (`$0.2231` LLM + `$0.0335` Jev), `0` errors, `0` truncations across all 48 runs.
- **Honest nuance:** On small 6-skill catalogs, bare models already scored near ceiling on single-winner `Top-1` (`96–100%`), so most of the composite gain came from enforcing tight, non-bloated metadata (`<=200c`: `39% -> 100%`, cutting prompt tax by `-30%`). On `gpt-6.2-sol` (which already wrote `152c` bare), compressing further to `138c` cost 1 Jev Top-1 case (`-0.011`), matching the known compression divergence between frontier models and lightweight decision routers.

---

## 4. Stage-2 Deterministic Behavioral Lift: `ui-craft` (One-Shot Prose Baseline)

Evaluated via [`evals/lift_ui_craft.py`](lift_ui_craft.py) on [`evals/datasets/ui_craft_cases.json`](datasets/ui_craft_cases.json) (4 messy desktop screens across Fintech, Clinical, CI/CD, and Warehouse Ops + 2 clean Masterwork controls that should be left untouched).

- **Zero-leakage prompt & one-shot setting:** The model receives only the raw HTML and required interactive capabilities — zero hints about `boldShare`, `pxCageEnergy`, or whether the screen is already clean, and **no tool loop** to invoke `ui-craft.mjs`.
- **3 paired arms:** `bare` vs. length-matched generic frontend craftsmanship `control` vs. `skills/ui-craft/SKILL.md`, with `reasoning_effort="low"`, `max_tokens=16384`, `temperature=0`.
- **100% deterministic Playwright oracle ([`evals/grade_ui_craft.mjs`](grade_ui_craft.mjs)):** Zero JS page errors + zero horizontal overflow at `1440×900` + executable click/selector capability parity + hard Rollback Veto + calibrated Masterwork convergence (messy) or restraint score (clean controls).

| Model | Bare Comp | Control Comp | **Skill Comp** | Paired $\Delta$ vs. Bare | Paired $\Delta$ vs. Control | Messy Comp (Bare / Ctrl / **Skill**) | Clean Restraint (Bare / Ctrl / **Skill**) |
| --- | ---: | ---: | ---: | ---: | ---: | :---: | :---: |
| `anthropic/claude-haiku-5.5` | 0.579 | 0.373 | **0.847** | **+0.269** | **+0.475** | 0.383 / 0.234 / **0.771** | 0.970 / 0.650 / **1.000** |
| `openai/gpt-6-luna` | 0.479 | 0.392 | **0.744** | **+0.265** | **+0.352** | 0.493 / 0.362 / **0.791** | 0.450 / 0.450 / **0.650** |
| `deepseek/deepseek-v4.1-flash` | 0.427 | 0.367 | **0.872** | **+0.445** | **+0.505** | 0.315 / 0.325 / **0.860** | 0.650 / 0.450 / **0.896** |
| **Pooled (n = 18 pairs)** | **0.495** | **0.377** | **0.821** | **+0.327** `[+0.224, +0.438]` | **+0.444** `[+0.373, +0.522]` | **0.397 / 0.307 / 0.807** | **0.690 / 0.517 / 0.849** |

- **Cost & integrity:** `$0.2526` total, `0` errors, `54/54` hard-pass (`100%` capability preservation, `0` JS errors, `0` Rollback Vetoes).
- **What moved the needle (`v1 -> v2`, `+1` line net in `SKILL.md`):**
  1. On the initial `v1` run, prose alone scored `0.523` (`+0.071 [-0.040, +0.175]` vs. bare, `+0.127 [+0.006, +0.235]` vs. control): clean restraint improved (`0.572 -> 0.822`), but messy subscores stalled on two missing CSS definitions (`boldOk = 0.086`, `wrapOk = 0.125`). Models demoted `700 -> 600` (which still counts toward `boldShare`) and faded outer borders instead of stripping nested box-in-box containers.
  2. Stating those two general sensor definitions explicitly in `SKILL.md` (`font-weight: 400–500` `< 600` for body/cells/labels/nav vs. `600–700` only for headings/headline metrics; strip outer `border`/`box-shadow`/`background` completely when direct children already carry contours) lifted `boldOk` `0.086 -> 0.697`, `wrapOk` `0.125 -> 0.833` (vs. `0.000` bare/control), messy composite `0.373 -> 0.807`, and pooled lift to **`+0.327 [+0.224, +0.438]`** vs. bare and **`+0.444 [+0.373, +0.522]`** vs. control.
  3. **Honest methodological note:** Because `v2` was refined after inspecting `v1`'s subscore failure modes on these 6 screens (even though only general sensor physics were added, never case markup), treat this as an in-distribution iteration until verified on fresh held-out screens. Generic length-matched UI polish scored *worse* than bare in both runs (`0.396` and `0.377` vs. `0.452` and `0.495`).

---

## 5. Stage-2 Multi-Modality Empirical Study: `entropy-sweep`

Evaluated on [`evals/datasets/entropy_sweep_cases.json`](datasets/entropy_sweep_cases.json) across two strictly separated phases (all budgeted API calls executed via Vercel AI Gateway with hard pre-call USD caps and zero-LLM-judge deterministic oracles: executable Python conformance + alpha-renamed AST/primitive Vendi, pinned `typesafe-ai/jev` hidden-regime recall + `openai/text-embedding-3-small` Vendi & Mode-Escape, HTML/CSS DOM topology vs. style Reskin Alarm, and unseen Image Shot-List + Prose Discourse Vendi).

### Phase 1 — `dev` Factorial Ablation (13 arms × 8 `dev` tasks across Code, Arch, UI; `$0.84` spend)

- **Blind identical same-model fan-out collapses:** `K` isolated calls to the same model (`claude-haiku-5.5`) scored dead last (`0.336` at `T=0.7`, `0.369` at `T=1.0`, Code Vendi `1.0–1.7 / 5.0`, only `9/36` Arch regimes).
- **Blind multi-model ("Council-style") beat same-model everywhere (`+0.161 [+.098, +.227]`, 8/0 wins) — with an important task-type split:** On open-ended tasks, blind multi-model **beat bare single-call** on Architecture hidden-regime coverage (`14/36` vs. `13/36`, **+55%** over same-model `9/36`) and nearly doubled bare on registered UI (`0.615` vs. `0.357`, **+42%** over same-model `0.432`). Its pooled score (`0.497`) was dragged down by textbook Code tasks (`0.410` vs. `0.750`), where asking 5 models for *one* implementation of `top_k` naturally converges on the canonical textbook algorithm compared to asking 1 model for *five different* ones.
- **Central structural plan-first dominated textbook/constrained tasks (`0.761` relaxed UI; `0.950` Code with 5/5 distinct families on every task at `$0.030`).**
- **External seeds vs. structural axes split cleanly by role:** Curated external oblique seeds beat LLM self-chosen analogies (`+0.090 [+.020, +.179]`, 6/2 wins) and 2-step abstracted news (`extract → translate → discard`) beat raw news (`0.509` vs. `0.463`), pushing Mode-Escape higher (`0.35–0.43` vs. `0.30` bare) — **but** replacing structural axes with seeds *hurt* systematic coverage (`oblique − axes = −0.051`, `10/36` vs. `15/36` hidden regimes).

### Phase 2 — Locked `ood_heldout` Validation (12 untouched OOD tasks across 5 modalities × 4 models, `n = 48` pairs; `$2.41` spend, `0` API errors/truncations)

Evaluated `bare`, length-matched neutral `control` (`7,331` chars), `verbalized` sampling (arXiv:2510.01171), verbatim `skills/entropy-sweep/SKILL.md` (`skill`, single-call), and **Plan-First Heterogeneous Fan-Out** (`hetero`: central disjoint plan allocation + isolated execution across 5 model families) across `claude-haiku-5.5`, `gpt-6-luna`, `gemini-3.8-flash`, and `claude-sonnet-5.5`:

| Comparison | Pre-Registered $\Delta$ `[95% CI, pairs]` | Post-Hoc Fix $\Delta$ `[95% CI]` | Headline Read |
| --- | ---: | ---: | --- |
| `skill` (1-call prose) − `bare` | `+0.027 [-0.013, +0.069]` | `+0.033 [-0.001, +0.071]` | **Null** on 1-call prose alone (CI crosses 0) |
| `skill` (1-call prose) − `verbalized` | `+0.022 [-0.009, +0.052]` | `+0.008 [-0.019, +0.034]` | **Tied** with 2-sentence Verbalized Sampling |
| `skill` (1-call prose) − `control` | **`+0.045 [+0.006, +0.081]`** | **`+0.056 [+0.028, +0.084]`** | Largely control falling (`cleaned ctrl − bare = -0.048`) |
| **`hetero` (plan-first multi-model) − `bare`** | **`+0.074 [+0.023, +0.131]`** | **`+0.066 [+0.021, +0.115]`** | **Significant win** (`UI 0.695 → 0.927`, `Prose 0.469 → 0.626`) |
| **`hetero` − `verbalized`** | **`+0.068 [+0.009, +0.141]`** | **`+0.040 [+0.006, +0.076]`** | **Beats Verbalized Sampling** (CI excludes 0) |
| **`hetero` − `control`** | **`+0.092 [+0.044, +0.143]`** | **`+0.089 [+0.040, +0.140]`** | **Largest lift across all 5 modalities** |

- **Key anti-collapse & honesty takeaways:**
  1. **UI Reskin Alarms dropped 6× → 0%:** `bare` triggered Reskin Alarms on `14.6%` of UI pairs (`12.5%` control), single-call `skill` cut that to **`2.4%`**, and `hetero` reached **`0.0%`** (`UI composite: 0.695 bare → 0.737 skill → 0.927 hetero`).
  2. **Long generic system prompts actively compress diversity:** A post-hoc cleaned neutral control (7,331 chars) scored **below bare** (`-0.048 [-0.099, -0.003]`), prompting us to cut `SKILL.md` in half (~45 lines, `~3.8k` chars) and steer quick single-pass prose toward lightweight Verbalized Sampling while reserving full `entropy-sweep` for **Plan-First Heterogeneous Fan-Out** and tool-verified structural checks.
  3. **Honest caveats:** On `Image` shot-lists (`0.963` bare ceiling) and `Code` (`0.793` bare, `4.00/5` families), bare frontier models already had little headroom; `hetero`'s UI/prose gains partly reflect longer outputs (`8.8k` vs. `4.5k` chars) and explicit structural moves while trailing `skill` on `Arch` hidden-regime recall (`0.306` vs. `0.389`).

### Phase 3 — `ui-craft`-Style Collapse Physics Calibration & Culprit-Repair Study (`reference-32`, `$1.96` spend, `0` errors)

Modeled directly on `ui-craft`'s `reference-61` methodology: curated 32 paired 4-option exploration sets (`16 Admired` vs. `16 Collapsed` across Architecture RFCs, Code, UI Reskins, and Visual/Ideation; split `16 dev` / `16 locked ood_heldout`) and compared 4 competing collapse sensors (`typesafe-ai/jev-1.16.0`, `openai/text-embedding-3-small`, lexical shingles, and hand-coded heuristics):

| Sensor | `dev` AUC | **Locked `ood_heldout` AUC** | Admired → Collapsed Median | Finding |
| --- | ---: | ---: | :---: | --- |
| Lexical Vendi (`V_lex/4`) | 0.61 | **0.55** | `.976 → .978` | **Falsified** (fooled by paraphrases/wrappers) |
| Embedding Vendi (`V_emb/4`) | 0.61 | **0.62** | `.590 → .617` | **Falsified** (**inverted `0.12` on Code!**) |
| Hand-Coded Heuristics (`V_heur/4`) | 0.69 | **0.75** | `.858 → .744` | **Falsified** as universal sensor (`0.44` Code, `0.50` Visual) |
| **`vendi_jev` (`jev-1.16.0`)** | **1.00** | **1.00** | **`.982 → .315`** | **Clean separation across all 4 modalities (`1.00` each)** |
| **`max_collision` (`jev-1.16.0`)** | **1.00** | **1.00** | **`.175 → .975`** | **`0/8` false alarms, `8/8` recall; `16/16` partial-collapse top-1** |

- **Culprit-Repair & Restraint Loop (6 held-out cases × 3 models × 3 replicates = `18` pairs; Haiku, Luna, Sonnet):**
  - `sensor_guided` (`0.919` pooled) achieved **`18/18` (`100%`) clean restraint** on already-diverse sets (`+0.097 [+0.028, +0.181]` vs. bare `11/18`, `+0.139` vs. `operator_only` `10/18`), while `operator_only` (anchor-inversion prompt without hard-freezing borderline pairs) achieved the **highest collapse repair (`30/36` repaired to `STOP` vs. `25/36` bare, `23/36` frozen-culprit `sensor_guided`)**.
  - **Actionable design fix shipped in `v2`:** We deleted the falsified 1,000-line heuristic/seed script, kept Jev strictly as the calibrated **`STOP` gate (`max_collision < 0.805`) + ranked culprit diagnostic (`>= 0.50`, never hard-freezing borderline pairs)**, and paired it with un-frozen Anchor Inversion (`I`) + Ground/Council (`R`/`C`) operators.
  - **Honest caveats:** `reference-32` was author-constructed with 4-of-4 total collapse sets (thin margin `0.76` max Admired vs. `0.87` min Collapsed; reversing option order flipped 1 borderline Code set to `0.87`), and Part 2 used the same Jev sensor to guide and grade (non-Jev embedding Vendi barely moved `+0.01..+0.03`). In a separate `$6.35` v2 pilot on ALK, **Exp 4** (`claude-opus-5.5` identical twins on 6 open design questions) independently corroborated Jev's advantage over embeddings: real 2026 news beat a topic-matched placebo by `+0.15 [+0.03, +0.28]` on Jev displacement (`0.50` vs. `0.35`, 5/6 wins) while `text-embedding-3-small` saw `-0.002` (`0.238` vs. `0.239`).

### Phase 4 — Type-2 "Neighboring Clichés" Blind OOD Probe (`n = 24`, committed in `evals/datasets/entropy_sweep_type2_ood.json`)

![Type-2 Collapse & Blind OOD Validation](../assets/figures/06-type2-collapse.svg)

Prompted by observing that `Loading spinner / Skeleton screen / Progress bar` stayed below the `0.805` pairwise clone gate (`0.39–0.71`) despite sharing one unchallenged framing (*"the user still waits"*), we tested three candidate Type-2 detectors on a **16-case author `dev` split** and then evaluated frozen pre-registered rules on **24 blind OOD cases** independently authored by `claude-opus-5-6` (12) and `gpt-6.3-astra` (12) with all `dev` topics banned (`12` Type-2 cliché sets vs. `12` distinct sets, including `11` hard textbook-engineering controls):

| Signal | `dev` AUC (`n = 16`) | **Blind OOD AUC (`n = 24`)** | Outcome |
| --- | ---: | ---: | --- |
| `max_collision` (current `0.805` gate) | 0.883 | 0.924 | `0/12` caught at `0.805` (Type-2 sits at `0.07–0.72`) |
| `min(anchor_by_option)` | 0.984 | **0.642** | **Falsified / overfit `dev`** (`0/12` at `≥ 0.85`; cut) |
| `mean(anchor_by_option)` | 1.000 | **0.753** | **Falsified / overfit `dev`** |
| **`shared_framing` (1-Q `$0` set probe)** | 0.945 | **0.965** | **Held up cleanly** (`12/12` neg `≤ 0.63`, median `0.165`) |

- **Pre-registered verdict:** Our frozen `0.85` gate hit `4/12` (`33%`) recall with `0/12` false alarms — below the pre-registered `≥ 75%` promotion bar — so `shared_framing` is shipped in `entropy_sweep.py` strictly as a **non-gating diagnostic (`shared_framing` + `framing_warning` at `≥ 0.70`)** rather than overriding `STOP`. *(Post-hoc note: OOD negatives peaked at `0.63` while `10/12` Type-2 sets scored `0.70–0.97`, leaving a clean `0.63–0.70` gap to validate on a future held-out split before any gate change.)*

---

## 6. Stage-2 Deterministic Lift: `ui-craft` Component Geometry

Tests ten geometry rules adapted from [a post by @jaimintf](https://x.com/jaimintf/status/2136486360114659450). Each rule became a measurement on the rendered page ([`grade_ui_geometry.mjs`](grade_ui_geometry.mjs)) and two cases in different domains ([`datasets/ui_geometry`](datasets/ui_geometry)):

- **Fix (10, `dev`):** a page with the defect planted in it and a neutral "review how this renders" prompt.
- **Build (10, held out):** a short product brief that never mentions the rule.
- **Trap (5, held out):** a correct page where following the original prompt literally does harm, such as reserving three title lines when no title wraps.

Four arms: `bare`, length-matched `control`, `before` (ui-craft at `e292337`), and `skill` (with the geometry section). Three models (`claude-haiku-5.5`, `gpt-6-luna`, `deepseek-v4.1-flash`), 3 repeats, one shot, no tools.

| Pass rate | Bare | Control | Before | **Skill** | Skill − bare (95% CI, resampled by case) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fix | 37% | 29% | 37% | **88%** | **+0.51** `[+0.30, +0.71]` |
| Build | 68% | 58% | 58% | **84%** | |
| Trap | 98% | 96% | 98% | **98%** | |
| Held out (build + trap) | 78% | 70% | 71% | **89%** | +0.11 `[0.00, +0.24]` |

Against `before`, the held-out gain is +0.18 `[+0.04, +0.33]`.

| Rule | Fix: bare | Fix: skill | Build: bare | Build: skill |
| --- | ---: | ---: | ---: | ---: |
| Sidebar columns | 0% | **78%** | 67% | **67%** |
| No false peaks | 22% | **100%** | 78% | **100%** |
| Nested corner radius | 78% | **100%** | 100% | **100%** |
| Route above the sheet | 100% | **100%** | 89% | **78%** |
| Prices line up | 22% | **78%** | 44% | **100%** |
| Whole nights | 11% | **33%** | 89% | **78%** |
| Ring gaps stay open | 89% | **100%** | 67% | **78%** |
| Eyes line up | 0% | **100%** | 56% | **100%** |
| QR quiet zone | 33% | **100%** | 0% | **67%** |
| Spin around the center | 11% | **89%** | 89% | **78%** |

**What it shows**

- The section mostly helps small models *notice and repair* these defects. When building from scratch they already get many right, so the held-out gain is smaller and its interval touches zero.
- **`claude-sonnet-5.6` passed 25/25 with no skill** (one run per case). These rules are scaffolding for smaller models and are candidates for removal as those models improve.
- Clearest gains: QR quiet zone, eye alignment, card rows, curves, 3D pivot. The map/sheet rule had no headroom. The midnight rule looked weak here (33% of fixes) but did better in the ablation below (67% vs. 0% without it).
- The rules did not cause over-correction: traps stayed at 98%.
- The original six-screen benchmark (section 4) did not regress: 0.806 on re-run vs. 0.821 before.

**Caveats**

- Each result cell is 9 runs of one page or brief, so read single-rule differences as directional. The same author wrote the rules, pages, and checker.
- Truncated replies count as failures: 2 bare, 7 control, 8 before, 6 skill, all `deepseek`. Excluding them (a post-hoc view), held-out skill − bare is +0.14 `[+0.04, +0.26]`.
- After the held-out run, inspection found that the ring check ignored very pale segments. It was fixed, added to the self-test, and every saved page re-graded; one verdict changed, in favor of `skill`.
- One wording change was tried on `dev`, made no difference over 30 runs, and was dropped, so the shipped rules are the first draft.
- The description was then widened to mention components. On 96 trigger prompts (5 new) Top-1 stayed at 97.9% and `ui-craft`'s margin rose from +0.78 to +0.99 (final description). `hn-02`, already misrouted to `zoom-out`, now goes to `ui-craft`.

Total spend including tuning and the Sonnet check: about $6.50.

### Is each rule necessary? (leave-one-out ablation)

Full skill vs. the same skill with only that rule's bullet deleted, on that rule's fix and build cases. Criterion set before the run: deleting the rule must lower its pass rate, by a one-sided permutation test within case and model, Holm-corrected over ten rules, p < 0.05. 30 runs per cell.

| Rule | With | Without | Drop | p (corrected) | Necessary |
| --- | ---: | ---: | ---: | ---: | :---: |
| Eyes line up | 90% | 33% | 57 pts | <0.001 | yes |
| No false peaks | 90% | 43% | 47 pts | 0.002 | yes |
| QR quiet zone | 77% | 33% | 43 pts | 0.002 | yes |
| Prices line up | 93% | 57% | 37 pts | 0.003 | yes |
| Spin around the center | 90% | 53% | 37 pts | 0.002 | yes |
| Sidebar columns | 87% | 53% | 33 pts | 0.007 | yes |
| Nested corner radius | 100% | 73% | 27 pts | 0.004 | yes |
| Whole nights | 73% | 47% | 27 pts | 0.034 | yes |
| Ring gaps stay open | 98% | 77% | 21 pts | <0.001 | yes |
| Route above the sheet | 100% | 97% | 3 pts | 0.497 | **not shown** |

- **Nine of ten are necessary for these small models; the map/sheet rule is not.** Without it, models still passed 29/30, so it was cut from `SKILL.md`. Its cases stay in the dataset. The lift numbers above were measured with all ten rules.
- The ring rule missed the bar in the main run (93% vs. 80%, p = 0.14). The row above is a follow-up on fresh runs only (90 per cell, single test), prompted by that near miss. The effect is almost entirely `gpt-6-luna`.
- Corner radius, whole nights, 3D pivot, and mostly sidebar columns matter for *repairing* pages; on builds, models did about as well without them.
- "Necessary" is limited to these models and cases. `claude-sonnet-5.6` passed every case with no skill at all.

Cost: $3.84. Reproduce with `lift_ui_geometry.py --split all --ablate --reps 5`.

---

## Reproducing

```bash
# Stage 1 (~$0.006)
python3 evals/trigger_eval.py --label reproduce

# Stage 2: skill-design (~$0.26 across 4 models)
PYTHONPATH=evals python3 evals/lift_skill_design.py

# Stage 2: waist-audit (~$0.22 across 3 models)
PYTHONPATH=evals python3 evals/lift_waist_audit.py

# Stage 2: ui-craft (~$0.26 across 3 models; --dry-run-oracle is $0)
PYTHONPATH=evals python3 evals/lift_ui_craft.py

# Stage 2: ui-craft component geometry (self-test is $0; ~$1.40 dev, ~$2.90 held out)
node evals/grade_ui_geometry.mjs --self-test
PYTHONPATH=evals python3 evals/lift_ui_geometry.py --split dev --reps 3
PYTHONPATH=evals python3 evals/lift_ui_geometry.py --split heldout --reps 3
```
