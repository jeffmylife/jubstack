---
name: zoom-out
description: "Reframe a recurring bug, tactical patch, or single-case schema in an existing repo to de-overfit across sibling paths and pitch a clean-slate rethink (not AI harnesses, PRs, or greenfield bets)."
---

# Zoom Out & De-Overfit

Step back from the immediate bug, tactical patch, schema, skill, or design — do **not** stop at local root cause or accept a fix silently molded to one pet example. Treat recurring friction or repeated special cases as evidence of **overfitting** or a wrong underlying primitive.

Before answering, inspect concrete sibling cases: other channels, callers, or older-vs-newer subsystems in the repo; other languages, connectors, or repos for a skill or DSL; or other real usage shapes. Ground every point in observed files or cases, never generic platitudes.

Answer sharply across five lenses:

1. **What is this really an instance of?** Name the broader failure class or system tension underneath the symptom — or state plainly if it truly is an isolated local defect.
2. **De-overfit against sibling cases:** Audit whether the proposed fix, schema, skill, or design is overfit to today's repo, first customer, or pet example. Report both **confirming** and **disconfirming** evidence from real sibling cases (different callers, domains, languages, or edge regimes). Separate accidental local quirks from the general shape — and if the fix already generalizes cleanly across siblings, say so instead of inventing breakage.
3. **How do the best systems eliminate this?** Ask honestly: *do mature systems that solved this problem even have this bug, or did a better primitive make it unrepresentable?* Point out where the current abstraction forces special cases, opt-in safety, or duplicate mechanisms.
4. **The clean-slate ("boil the ocean") take:** When a real structural tension or recurring failure class exists (or when asked to rethink), pitch at least one radical or uncomfortable alternative — *what inversion, deleted concept, or rewritten core primitive would erase this whole category of problems?* Skip manufactured rewrites when the local fix cleanly solves an isolated issue.
5. **Now vs. later:** Draw a crisp line between any small, high-leverage de-overfitting change worth folding in now versus bigger architectural bets worth deciding separately.
