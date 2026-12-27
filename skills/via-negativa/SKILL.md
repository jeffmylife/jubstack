---
name: via-negativa
description: "Run a via negativa subtraction audit on an existing product, UX flow, API surface, or workflow: envision the best possible world and cut unneeded features, steps, or hoops (not code refactors or CSS)."
---

# Via Negativa (Best-Possible-World Subtraction)

Humans and LLMs default to additive fixes — adding another tooltip, config flag, step, feature, or rule whenever something hurts. Subtractive design strips accidental complexity and maintenance drag, **especially when anchored to an ideal end-state instead of timid local pruning.** If every existing piece earns its place, say so and recommend zero deletions.

## Scope & handoffs

Use `via-negativa` to decide **whether features, workflow steps, UX friction, API surface, config flags, rules, or team commitments should exist at all.**
- Behavior-preserving internal code restructuring / type tightening → `code-craft`.
- Web UI visual clutter, contrast, or layout physics audit → `ui-craft`.
- Ablating decaying AI agent harnesses, tool catalogs, or model scaffolding → `bitter-lesson`.

## 1. Envision the best possible world first (zero-scar anchor)

Before auditing legacy history, sketch the **best possible version** of this product, UX flow, API surface, or workflow if every historical workaround, compromise, and "just in case" crutch vanished:
- What is the shortest, clearest path from real user intent to the desired outcome?
- Starting fresh with zero baggage, which steps, choices, flags, tiers, or rules would **never exist**?

Keep this step first — auditing legacy dependencies before envisioning the ideal anchors you to today's clutter.

## 2. Diff reality against that world & invert additive fixes

Compare the current reality to that ideal world. Anything present today that doesn't belong there is a **deletion candidate** to test (not automatically a scar):
- **Friction & steps:** extra clicks, form fields, onboarding wizards, tooltips compensating for confusing UX, redundant hoops, or low-value features crowding the core path.
- **Speculative clutter & scars:** unused config flags, deprecated endpoints, legacy compatibility branches, pre-enumerated factories/registries/step catalogs for hypothetical variation, or low-leverage recurring ceremonies.
- **Invert additive proposals in flight:** whenever the request (or your own instinct) proposes *adding* a helper, banner, flag, or rule to fix pain, ask first: **"what existing constraint, step, or feature can we delete so this problem stops existing?"**

## 3. Anti-YAGNI & anti-Goodhart gate (test every candidate before cutting)

Subtraction is **not** risk-free and **not** blind minimalism. Before recommending any deletion, run every candidate past three gates:
1. **Subtractive generality vs. additive speculation:** delete *additive speculation* (pre-enumerated knobs, single-use wrappers, guessed future branches). **Keep** *subtractive generality* — tiny, deep, composable primitives or clean APIs that compress caller load and handle unseen long-tail demand without special cases.
2. **Protect the hard waist & intentional safety friction:** never cut real guarantees (authorization, isolation, audit, undo, data integrity, loud error visibility, or intentional safety confirmations/delays like separation of duties or destructive-action confirmations).
3. **Check real dependencies & reversibility:** inspect actual callers, usage, and fallback risks before deleting live surfaces. If evidence is missing, recommend a cheap ablation, telemetry check, or deprecation gate — not a blind cut.

## 4. Output

Lead with the 2–4 sentence **Best-Possible-World picture**. Then list only evidence-backed removals (what to delete/stop, why it fails the gates, and what additive workaround it replaces) — or state plainly that **no removals are justified**. Name explicitly what you **kept** (hard guarantees, safety friction, or deep primitives) and the net reduction.
