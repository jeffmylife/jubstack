---
name: antifragile
description: "Reshape a system, product, or business for antifragility—bounded ruin, barbell splits, and upside from shocks, volatility, or AI leaps (not agent harnesses, early idea vetting, or code refactors)."
---

# Antifragile Design

Reshape software, architectures, products, UX, or businesses so volatility, tail shocks, or model leaps become a tailwind while downside stays strictly bounded. Skip textbook Taleb definitions; apply the payoff test and structural moves below. If the design already caps ruin and benefits from real volatility, say so and make zero changes.

## Scope & handoffs

- Auditing decaying AI agent pipelines, tool catalogs, or fixed menus → `bitter-lesson`.
- Vetting an early startup or product bet's weakest assumptions → `stress-test`.
- Designing a late-bound agent runtime and governed door → `narrow-waist`.
- Removing existing features, workflow steps, or friction by subtraction → `via-negativa`.

## 1. Test real convexity & kill existential ruin first

Name the **real stressors** facing the system (traffic or demand swings, tail user requests, model/platform shifts, API churn, operator error) and test the payoff curve honestly:
- **True convexity (same-mean test):** compare stable vs. variable/surprising demand *at the same mean*, including costs. Capped downside alone is **not** convex (e.g. a capped revenue curve $f(x) = \min(x, 100)$ loses expected value under volatility). Volatility only helps when upside accelerates faster than downside drops.
- **Zero-ruin rule:** eliminate any path with existential or irreversible tail loss (unbounded credential blast radius, unrecoverable data corruption, fatal cash/legal ruin) before chasing upside. Do **not** treat ordinary, reversible startup conveniences (like choosing one database or payment vendor early) as ruin.

## 2. Antifragile to the Bitter Lesson *(when AI or platform shifts are a live stressor)*

If stronger models or platform churn can invalidate the product, reshape the bet around the **consequences of model strength** (`Capability ↑ ⇒ Blast Radius ↑`, `Generation Cost → 0 ⇒ more demand for durable data, boundaries, verification, and pluggable transports`) and test against four worlds:

| World | Antifragile requirement | Move if it fails |
| --- | --- | --- |
| **1. Tech/models stall 2 years** | Downside stays bounded; real value holds today. | Cut speculative burn; anchor on an active workflow. |
| **2. Execution gets 10× smarter & near-free** | Volume, long-tail reach, or margin grows faster than price compression. | Own the constraint, data, boundary, or distribution that scales with volume. |
| **3. A dominant platform bundles the surface** | Users still need what sits underneath or across vendors. | Decouple the durable core (vault, schema, ledger, cross-vendor seam) from churn-prone wrappers. |
| **4. Upstream/downstream bottleneck loosens** | Unlocked long-tail supply flows into you instead of stranding you. | Re-map where the *next* queue forms and align to capture the new volume. |

Skip this table on non-AI domains; run the same multi-scenario stress test against that domain's actual shocks instead.

## 3. Structural moves

- **Barbell split:** pair an ultra-conservative core (hard invariants, durable schema, cash/reversibility floor) with cheap, isolated, high-upside bets at the edge — avoid fragile middle compromises.
- **Reversibility over prediction:** drive irreversibility toward zero (undo, shadow/replay, canary rollback, editable late-bound layers, short reversible commitments) so small capped experiments capture open-ended tail upside without forecasting.
- **Hormetic loops by failure mechanism:** turn recurring or novel *classes* of tail failure into permanent regression tests, eval cases, or tighter invariants — not a noisy one-off test per trivial typo.
- **Make hidden fallbacks loud first:** do not blindly delete bounded, user-protecting fallbacks (like cached read degradation) and cause an outage. Surface hidden retries, fallbacks, and averaged metrics with clear alerts first; remove a fallback only when evidence shows it conceals real damage.

## 4. Output

Report in plain language (no forced jargon): the concrete ruin or concavity risks found (or why none exist), the relevant shock test, and only the highest-leverage structural moves — plus what you can **stop trying to predict**.
