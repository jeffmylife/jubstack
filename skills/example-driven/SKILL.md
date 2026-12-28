---
name: example-driven
description: "Design or review feature behavior through executed examples—ordinary and design-challenging extremes—showing actual outcomes side by side (not visual polish, code cleanup, or PR verdicts)."
---

# Example-Driven Development

Choose examples that could change the design, then show what actually happened when you ran them. When AI writes most of the code, concrete **executed** examples serve both design (catching broken assumptions early) and review (letting a human understand behavior in under a minute without reading the diff).

If a feature genuinely has one narrow shape (a static card, a single-value converter, a pure formatter), stay simple—test only its real input edges and skip heavy scenarios.

## 1. Map design-challenging examples (not variations of the happy path)

Pick ordinary usage plus the independent extremes most likely to challenge *this* design—do not manufacture cases to hit a quota. Focus on **different demands on the design**, not merely different inputs:

| Domain | Ordinary example | Design-challenging example | Evidence that matters |
| :--- | :--- | :--- | :--- |
| **UI** | Typical few items | Burst of 50 repetitive items with 1 high-risk outlier | What the user sees and the effort/safety to act |
| **API** | Clean write | Retry after timeout following a committed write | Response + number of persisted side effects |
| **Workflow** | Steps finish in order | Cancellation races with completion | Final state + external effects triggered |
| **Policy** | One matching rule | Two applicable rules disagree, or missing attributes | Decision + reason |
| **Data** | Complete record | Late correction to already-aggregated data | Output before and after correction |

Distinguish observed real usage from guessed assumptions.

## 2. Predict before running

Before running the code, state for each example **what should remain true (or deliberately change)** and which assumption it tests. Without a prior expectation, a slick showcase can quietly document wrong behavior.

## 3. Probe the most discriminating example early

Before locking in a design, exercise the single example most likely to break your abstraction (via a small throwaway probe or the real code; if pre-code, label predictions explicitly). When an extreme hurts:
- Upgrade the underlying primitive rather than bolting on special-case patches—**or** split two superficially similar cases when the example proves they need genuinely different semantics.

## 4. Execute through the repo's real path (zero hand-faked outputs)

Run the **actual implementation** across every mapped example using the project's own test runner, CLI, or browser harness (`pytest`, `vitest`, `ExUnit`, Playwright, etc.) so imports, auth, async code, and state changes are real. Verify that each intended condition actually occurred—never substitute prose claims or silent no-ops for execution.

## 5. Hand back one scannable comparison

Lead with the **most informative contrast** (typically ordinary vs. surprising or breaking), then note what broke, what changed, and what remains unverified:
- **Non-UI (APIs, workflows, policies, data, CLIs):** emit a compact table with expectations written before execution, never truncating the critical item or hiding side effects:
  `| Scenario | Input summary | Expected | Actual & side effects | Verdict |`
- **Web UIs (optional visual assembler):** after capturing screenshots with the project's browser harness—or for a standalone prototype—assemble them into one side-by-side sheet with this skill's bundled `scripts/contact_sheet.mjs` (`node <skill-dir>/scripts/contact_sheet.mjs <manifest.json> --out <sheet.html> [--png <sheet.png>]`).
