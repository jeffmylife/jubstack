---
name: code-craft
description: "Refactor a subsystem or diff for strong types, pure/impure seams, single-job modules, and clean abstractions without changing behavior, then present a before/after showcase."
---

# Code Craft

Scope: the subsystem or branch diff the person names. Keep behavior identical:
same outputs, errors, and guarantees. Fit the repo's layering rules and static
architecture checks with zero new exceptions.

## 1. Highest-leverage cuts (propose, then execute)

1. **Make illegal states unrepresentable.** Replace optional property bags and
   `"x" in y` checks with discriminated unions; collapse dual representations
   (e.g. `where` + `whereClauses`) into one canonical field; require capability
   tokens on the exact union branch that needs them.
2. **Collapse twin types into one parameterized IR.** When two layers maintain
   near-identical types plus `aToB`/`bToA` translators, parameterize one
   canonical type and alias it away.
3. **Separate pure policy from effectful doors.** Extract rules, limits,
   receipt validation, and error classification out of HTTP/DB/RPC handlers
   into pure `*Policy.ts` modules (plain data in, plain data out — no I/O,
   clock, or client handle).
4. **Split monoliths along real seams.** Break 1k+ line files into single-job
   modules (AST / parse / print; lex / parse / verify / capability door). Share
   canonical static policy tables once instead of duplicating allowlists.
5. **Prune dead abstractions, wire live ones.** Delete unused interfaces and
   error hierarchies; bind surviving specs with `as const satisfies ...` so
   metadata and runtime maps derive from one source.

## 2. High-value patterns (and what they save)

- **Required capability on one union branch:**
  ```ts
  export type OutboundRequest =
    | { ok: true; kind: "query"; body: string; permit: VerifiedPermit<Source, Tier> }
    | { ok: true; kind: "record"; body: null }
    | { ok: false; reason: string };
  ```
  *Why it saves:* makes an unverified query uncompilable and deletes defensive
  `"permit" in req` checks at every signing or execution door.
- **Zero-cost parameterized IR alias:**
  ```ts
  export type SourceGate = EffectiveView<"warehouse", CredentialTier>;
  ```
  *Why it saves:* deletes ~150 lines of bidirectional `Gate <-> View` adapters
  and eliminates dual-schema drift across policy, compiler, and tests.
- **Single-source spec:**
  ```ts
  export const FIXED_QUERY_SPECS = { ... } as const satisfies
    Readonly<Record<string, RegisteredComputation<Source, Tier>>>;
  ```
  *Why it saves:* credential tier, labels, rationale, and query text stay
  locked together; runtime lookup maps derive from one spec instead of drifting.
- **Pure `*Policy.ts` seam:** extracting `inspectDryRun` / `classifyError` out
  of an HTTP handler turns slow, mock-heavy integration tests into millisecond
  pure unit tests while keeping the transport door thin and readable.

## 3. Verify & showcase

- Run lint, architecture checks, typecheck, and touched test suites; sync any
  affected docs.
- **Show the craft** in your final reply:
  1. Before/after module map & line counts.
  2. Pure vs. impure layer diagram.
  3. 2–4 short verbatim snippets highlighting the best abstractions and the
     exact boilerplate or bug class each one killed.
  4. Verification proof.
