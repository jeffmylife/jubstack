---
name: code-craft
description: "Restructure or review working code in a diff or subsystem without changing behavior: de-slop, sharpen types, deepen modules, and isolate pure cores (not bug hunts, PR verdicts, or UI visuals)."
---

# Code Craft

Craft code you'd be proud to walk a teammate through — where a newcomer reads top-to-bottom and thinks *"of course it works that way."* Beauty in code isn't ornament or cleverness; it's **inevitability**: every fact, rule, and state has one owner, and tracing a real caller lets you understand more of the decision while carrying fewer facts across boundaries. Remove whatever exists only to compensate for that not being true.

Preserve outputs, errors, side effects, stored/wire formats, public APIs, and guarantees; fit the repo's layering with zero new exceptions. Before deleting or unifying anything, name what depended on it (callers, fallback catches, independent tests, field-stripping mappers, or changing authority) — if you can't rule it out, keep it and report suspected bugs separately.

## 1. Intent & scope

| Ask | Move |
| --- | --- |
| Review / recommend only | Ground findings in concrete files and stop — do not edit |
| Refactor a diff or subsystem | Read callers first; edit within scope. Propose first only if a contract must change or scope is unclear |
| Already clear and legible | Say so and make zero edits |

## 2. Choose the cut

| Signal | Move |
| --- | --- |
| Callers re-check or combine flags | Model only the states that actually occur; put required data on the branch that owns it |
| Two shapes plus translators | Unify only if they express the same facts and evolve for the same reason; otherwise keep the translation explicit |
| Rules buried in I/O or handlers | Pull pure decisions out as plain data in, plain data out; leave ordering and effects at the edge |
| A file with several reasons to change | Split where each resulting module hides complexity behind a much smaller interface |
| A layer that only forwards | Inline it; keep related facts adjacent and extract only when callers can forget the implementation |

## 3. Worked example & subtle traps

```ts
// Before: every caller reconstructs what success means
type FetchResult<T> = { ok: boolean; data?: T; error?: string };

// After: the producer establishes the invariant once (verify all producers satisfy it first)
type FetchResult<T> = { ok: true; data: T } | { ok: false; error: string };
```

- **Wrong move:** collapsing `{ loading, data?, error? }` into exclusive variants when stale data legitimately displays during a refetch — that deletes a real state.
- **Common representation traps:** narrower structural aliases don't strip extra fields at runtime (`JSON.stringify`), object variants don't match by value as `Map`/cache keys, wide string-keyed maps hide missing cases (`Record<Kind, T>` catches them), and bare `tsc --noEmit` checks nothing in solution-style `references` configs (use `tsc -b`).

## 4. Prove & show

- Run the repo's applicable typecheck, linters, architecture checks, and touched tests before and after, confirming they actually cover the edited files. Where coverage is thin on a moved rule, pin current behavior first or run a quick throwaway check script (and delete it afterward). Suggest — don't silently add — new repo-wide lint rules.
- Report the honest net change (including new/untracked files), what you deliberately left alone, what remains unverified, and — when a cut genuinely paid off — the before/after snippet (plus module map for a subsystem) that best shows the craft.
