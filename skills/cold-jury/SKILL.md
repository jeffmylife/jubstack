---
name: cold-jury
description: "Run context-isolated, multi-model adversarial reviews on a draft artifact (PR, spec, paper, or proof) by stripping author framing and reconciling falsifiable objections across cold reviewers."
---

# Cold Jury

Never let the authoring conversation grade its own homework. Context anchoring, sunk-cost momentum, and single-model blind spots systematically hide subtle bugs, circular proofs, and leaky designs.

## 1. Prepare a cold packet (strip persuasion)

Give reviewers **only** what they need to falsify the work:
- The concrete artifact (diff, spec, manuscript, proof, or experiment pre-registration) and exact file paths / commands to verify it.
- The claims or invariants the artifact purports to satisfy.
- **Strip out** author rationale, persuasive framing, prior review history, and hints about what you hope they conclude.

## 2. Dispatch independent reviewers

- Use **fresh, context-isolated sessions** (subagents or parallel delegates with zero shared history).
- When the harness supports multiple model families, run **at least 2 heterogeneous models** in parallel (different families catch non-overlapping failure modes). If only one model family is available, run distinct adversarial roles (e.g., security/boundary attacker vs. correctness/edge-case auditor).
- Instruct each reviewer:
  - Read-only inspection; verify claims directly against code, math, or data.
  - Return **only concrete, falsifiable findings** with exact file/line/equation citations and a counterexample or reproduction — no style nits or polite filler.
  - Explicitly call out what was *not* verifiable from the artifact alone.

## 3. Reconcile by evidence, not authority or majority vote

A single valid counterexample outvotes two reviewers who missed it — **and cold reviewers are also systematically prone to false positives and conservative overreach.** Because they are stripped of context and grand vision by design, even frontier models frequently dress risk-averse taste opinions as "Critical" findings or recommend cutting the boldest part of a design.

1. **Defend the vision; fix only earned findings.** Classify every finding before acting:
   - **Verified defect** (reproducible bug, broken math, scope contradiction, or concrete failure counterexample) → fix directly.
   - **Vision/taste overreach or false positive** (reviewer lacks broader intent, invents weak hazards, or pushes timid consensus) → **reject explicitly** with proof or rationale; do not dilute the core thesis to appease a reviewer.
   - **Genuine tradeoff / assumption dispute** → surface cleanly to the user with both sides.
2. Fix small verified defects directly; never spin up another reviewer just to confirm a typo.
3. For substantive rewrites, run a **fresh cold re-check** (new isolated context, never arguing with an earlier reviewer thread until it capitulates).

## 4. Report cleanly

Summarize findings by severity, cite which reviewer surfaced each issue, list exact fixes made, **explicitly call out any reviewer critiques you rejected and why**, and preserve unresolved tradeoffs with both sides' evidence.
