---
name: entropy-sweep
description: "Break mode collapse and overfitting across architecture, code, UI, images, or ideas with calibrated System-One collapse checks, heterogeneous models, and anchor inversion (not PR reviews)."
---

# Entropy Sweep

Two options with the same underlying mechanism, layout topology, algorithm, or framing count as **one** option, however differently worded or styled. Embeddings and lexical metrics are fooled by paraphrases, CSS reskins, and code wrappers — use the bundled System-One collapse sensor (`scripts/entropy_sweep.py`) as a calibrated **`STOP` gate**, then widen with surgical operators only when collapse actually fires.

Bundled zero-dependency tooling in this skill directory:
- `scripts/entropy_sweep.py` — pinned `typesafe-ai/jev-1.16.0` pairwise structural collapse sensor (`audit`, offline `decide`, `self-test`) accepting text, code, HTML, or native PNG/JPEG images (`~$0.0004`/audit; `1.00` held-out AUC on `reference-32` across Arch, Code, UI, and Visual/Ideation).

## 1. Signal → Action Routing

| Observed Signal | Operator | Smallest Safe Move | Stop Condition |
| :--- | :---: | :--- | :--- |
| One clear answer, bug fix in existing repo, bet vetting, or finished PR/spec | **Out of scope** | Drop this skill and do the task directly. | — |
| `audit` returns **`STOP`** (`max_collision < 0.805`) | **`STOP`** | **Make zero edits.** Your options already occupy distinct structural basins; pick on taste or build. | Reopen only if invariants fail. |
| `audit` returns **`EXPAND`** (all options collapse into `1` basin) or starting an open exploration | **`R` + `C` · Ground & Council** | Lock the 1-paragraph problem framing first, pull outside prior art (`R`), pre-ban obvious defaults in the brief, and dispatch fresh isolated branches across **3+ heterogeneous model families** (`C`: e.g., Claude, GPT, Gemini — use a fresh delegate for your own family on long threads, and swap out any delegate stalled at `starting`). | `audit` reaches `STOP` with invariants intact. |
| `audit` returns **`DISPLACE`** (partial collapse, or strong template/pet-example attractor) | **`I` · Anchor Inversion** | Inspect ranked `suspected_pairs` (`p_same >= 0.50` — do not hard-freeze borderline pairs). Name the shared assumption explicitly, **ban it**, and regenerate colliding options across orthogonal axes — with an **honest escape valve** (*"if the banned design still wins after building a true rival, say so and name the 1 upgrade to steal"*). | `audit` reaches `STOP` (`≤ 2` rounds). |
| Open greenfield ideation, or `R` / `C` / `I` still orbit one conceptual basin | **`W` · Live Wildcard** | Condition `1` additive slot on an unrelated live real-world event or cross-domain source: **extract one causal mechanism → discard source nouns/images completely → translate to a concrete constraint**. | Keep only if feasible and genuinely preferable. |

## 2. Modality Structural Axes (What Counts vs. Cosmetic Collapse)

| Modality | Real Structural Moves | Cosmetic Collapse (Counts as 1) |
| :--- | :--- | :--- |
| **Architecture & Ideas** | State ownership, coordination model, consistency/recovery mechanism, stakeholder/incentive boundary | Paraphrasing one hypothesis; swapping vendor/library names with identical data flow |
| **Code & Algorithms** | Data representation, evaluation strategy (eager/lazy/streaming), dominant primitive (heap/sort/bitmask/DP/partition) | Variable/class renames, syntax wrappers around `.sort()` or one hash scan |
| **UI & Layouts** | Layout topology (ledger, split-inspector, board/matrix, timeline, command-overlay), density, primary verb, disclosure | **Reskin diversity:** identical DOM wearing swapped palettes, fonts, gradients, or radii |
| **Images & Visuals** | Native aspect ratios recomposed per job (`16:9`, `3:4`, `3:2`, `1:1`), subject centroid & scale, camera height/cutaway, lighting | **Crop diversity:** cropping one centered 1:1 composition into multiple sizes |

## 3. Verification Loop (Bounded ≤ 2 Rounds) & Anti-Slop Vetoes

```bash
# Audit candidate set (scrub private user data/PII; shortlist to ≤10 options before auditing)
python3 scripts/entropy_sweep.py audit --input variants.json
```

**Hard Anti-Slop Vetoes (override every diversity metric):**
1. **Never trade validity for weirdness** — lock tests, required UI controls, or brand constants before sweeping; discard broken variants before auditing. Treat `anchor_lock` as *conventionality*, not badness — never reject the right design just because it scores conventional.
2. **Never mutate a `STOP` set** — rewriting already-distinct work degrades signal into gimmicks (`100%` clean restraint vs. `61%` bare).
3. **Never average surviving designs** — averaging incompatible directions recreates the default. Present the control plus `2–4` distinct valid survivors (or take the *deduplicated union* for edge-case/blind-spot coverage).

## 4. Presenting Results (Plain English & North-Star Re-Anchor)

Divergence is useless if the user cannot read the output or gets pulled off their goal:
- **One-line telemetry, zero paper-ese:** Report `audit` numbers (`verdict`, `max_collision`, `effective_basins`, plus `shared_framing` if `framing_warning` fires) in **one line** and strip invented acronyms or academic jargon from council proposals.
- **Walk one concrete example through every survivor:** Explain the control and each un-averaged survivor in 2–3 plain sentences on the *same* concrete task/query so the structural difference is immediately obvious.
- **Close with a North-Star split:** Separate **(a) blind spots / surgical upgrades to steal into the core build now** from **(b) true alternative bets vs. out-of-scope regimes to park for later**, then ask for one clear next move.

## 5. What Does NOT Work (Empirically Falsified)

- **Measuring structural diversity with lexical shingles (`AUC 0.55`), text embeddings (`AUC 0.62`; inverted `0.12` on code), or brittle hand-coded heuristics (`AUC 0.75`)** — fooled by paraphrases, CSS reskins, and code wrappers.
- **Hard-freezing individual pairs at the set-max `STOP` threshold (`0.805`)** — locks borderline duplicates (`~0.80`) in place and degrades repair (`23/36` vs. `30/36` for un-frozen anchor inversion); flag pairs down to `0.50` as diagnostics only.
- **Blind identical fan-out on one model** (collapses onto one attractor) or **long generic filler prompts** (adds token drag without breaking defaults).
- **Hardcoded analogy/headline decks, raw unabstracted news/images, or generative LLM originality judges** — use live context with *extract → discard* and decide winners on human taste or executable tests.
