---
name: runtime-ontology
description: "Turn unstructured files or messy records into a disposable, queryable Parquet/DuckDB table or mini-graph on demand using decision + extraction models, SQL, and sample verification (not static wikis)."
---

# Runtime Ontology

Build the structure your question needs when you ask it: a disposable Parquet table over messy files, plus an optional mini-graph. It complements `grep`, SQL, and RAG and replaces none of them.

> **Data privacy:** `mine`, `extract`, and `graph` send document text to third-party models via Vercel AI Gateway (`AI_GATEWAY_API_KEY`). Remove PII and secrets first.

## 1. Pick the tool

| Situation | Action |
| :--- | :--- |
| Exact ID, known string, or an existing structured column | `grep`, `rg`, or DuckDB SQL. No model calls. |
| Fewer than ~15 short files | Read them directly. |
| One-off search for rare needles (under ~5% of files), no counts or follow-ups | Hybrid RAG: BM25 + embeddings, then a reranker, then a reader. It tied this tool on accuracy at about half the cost. |
| Broad count, cross-tab, or `A AND NOT B` over ~20+ messy files | `mine` → `sql` → verify. |
| Numbers, dates, or IDs stated in prose | Gate rows with `mine` + `--where`, then `extract`. |
| New question about files already mined | `mine --append`; only the new columns cost money. |
| Relationships or a concept map | Narrow to 15–50 rows, then `graph --canonicalize`. |

**Evidence** ([V3 report](https://github.com/jeffmylife/runtime-ontology/blob/main/results/V3_REPORT.md)): on 2,000 NTSB crashes, columns chosen at question time beat a schema fixed in advance (0.561 vs 0.350 F1, same model) and tied RAG (0.586) and batched direct questions (0.567). On 806 clinical trials with broader queries, it beat top-80 RAG (0.681 vs 0.327), but that run was exploratory.

## 2. The loop

Set `RO="<this-skill-dir>/scripts/ro.sh"`. The wrapper finds the CLI on `PATH`, in a sibling checkout, or via `$RUNTIME_ONTOLOGY_REPO`.

1. **Define.** Read 5–10 files, then write 5–20 atomic fields that each describe something observable. Phrase them positively and invert in SQL. Give `choice` fields a definition per option plus an `other`. Run `lint-schema` (free).
2. **Read (`mine`).** The default model is `typesafe-ai/jev-1.16.0`: it tied Claude Haiku 5.5 on 500 crashes at about 1/14 of the cost. `perplexity/pplx-decider-flash-v1.3` is cheaper but scored lower (0.468 vs 0.561). For files over ~6,000 characters, pass `--chunk-chars 3200` to `mine` and `extract`; otherwise the tail is cut off.
3. **Extract.** Decision models do not compare numbers or dates reliably. Pull typed values from gated rows only, and compare them in SQL.
4. **Count (`sql`).** The table is `t`, with `item_id`, `source_uri`, `title`, `status`, `<field>`, and `p_<field>` (booleans) or `<field>_top_prob` (choices). Failed calls are `NULL`, never false.
5. **Verify.** Before reporting any count, run `verify-sample` with the exact predicate, read the sampled files at `source_uri`, and pass your tallies to `verify-score`. Report the estimate and its 95% CI, not the raw count: median raw count error on the NTSB benchmark was 36.5%.

`--budget` caps cumulative spend in the ledger, not the current run. Commands exit 2 if any row failed; rerun to retry only the failures, since successful calls are cached.

## 3. Worked example

```bash
mkdir -p work
cat > work/schema.json <<'JSON'
{"predicates": [
  {"predicate_id": "lost_control", "probe_type": "boolean",
   "instructions": "Does the driver report an actual incident of stalling, steering lock, brake failure, or unintended braking?"},
  {"predicate_id": "warning_light", "probe_type": "boolean",
   "instructions": "Does the narrative state that a dashboard warning light, display alert, or warning chime activated?"},
  {"predicate_id": "dealer_failed", "probe_type": "boolean",
   "instructions": "Does the narrative report that the defect remained or recurred after a dealer visit?"},
  {"predicate_id": "primary_symptom", "probe_type": "choice",
   "instructions": "Classify the primary symptom the consumer reports.",
   "options": {"powertrain": "Engine, stall, transmission, propulsion", "braking_steering": "Brakes, steering, suspension",
               "electrical": "Battery, charging, wiring, display", "other": "Does not fit the categories above"}}
]}
JSON
$RO lint-schema --input work/schema.json          # [] means no warnings
$RO mine ./complaints/ --schema work/schema.json --out work/t1.parquet

# A new question arrives: append one column
$RO mine ./complaints/ --append work/t1.parquet \
  --field 'towed: boolean | Did the vehicle become undriveable or require towing?' --out work/t2.parquet

# Exact values, only on the rows that matter
$RO extract work/t2.parquet --where "lost_control AND NOT warning_light" \
  --field 'speed_mph: number | Driving speed in MPH when the failure happened' --out work/t3.parquet

$RO sql work/t3.parquet "SELECT primary_symptom, COUNT(*) AS n, AVG(speed_mph) AS mph FROM t WHERE lost_control GROUP BY 1 ORDER BY 2 DESC"

$RO graph work/t3.parquet --where "lost_control AND dealer_failed" --canonicalize \
  --entity-types vehicle_model,failed_component,failure_mechanism \
  --question "Map recurring defects, failed parts, and vehicles" --out-dir work/graph

# Audit the exact predicate you will report; totals come from the verify-sample output
$RO verify-sample work/t3.parquet --where "lost_control AND NOT warning_light" --n 30
$RO verify-score --n-pos-total 49 --n-neg-total 101 --n-null-total 0 \
  --audited-pos 15 --true-in-pos 13 --audited-neg 15 --true-in-neg 1
```

## 4. What goes wrong

- **Packing `AND`/`NOT` into one question.** Mine atomic columns and combine them in SQL, which also keeps later pivots free.
- **A bare `other` option.** Without definitions on the other options it becomes a catch-all and lowers accuracy.
- **`COALESCE(p_x, 0)`.** This turns failed calls into "confirmed absent". Keep the `NULL`s and pass their count to `--n-null-total`.
- **Running `extract` or `graph` on every row.** It wastes money, and the graph becomes unreadable.
- **Trusting a clean-looking rare count.** At low prevalence, a few false positives can multiply the total.
