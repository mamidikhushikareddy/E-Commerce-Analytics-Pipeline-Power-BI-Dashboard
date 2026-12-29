# Product Pulse AI — Measured DAX performance

## Scope and method

- Tool: DAX Studio 3.6.2, Run Benchmark.
- Comparison: original PBIX model versus upgraded PBIP model, on the user's local machine.
- Workload: the same monthly review-text coverage query (below), three cold-cache and three warm-cache executions per model, as instructed.
- Source: user-provided DAX Studio benchmark summary screenshots and upgraded VertiPaq Analyzer screenshots.
- The upgraded model uses a recovered historical import snapshot. Model output equivalence and identical machine load were not independently verified. This is a small, local benchmark for this query, not a claim about whole-report runtime, all DAX measures or a production service.

```dax
EVALUATE
SUMMARIZECOLUMNS (
    dim_review_date[year],
    dim_review_date[month],
    "Total Reviews", [Total Reviews],
    "Text Reviews", [Text-Bearing Reviews],
    "Text Coverage", [Review Text Coverage]
)
ORDER BY
    dim_review_date[year],
    dim_review_date[month]
```

## Benchmark results

| Metric | Original | Upgraded | Reduction | Speedup |
| --- | ---: | ---: | ---: | ---: |
| Cold cache, average total | 222.33 ms | 23.33 ms | 89.51% | 9.53x |
| Warm cache, average total | 120.33 ms | 12.00 ms | 90.03% | 10.03x |
| Cold cache, average Storage Engine | 51.33 ms | 7.33 ms | 85.72% | 7.00x |
| Warm cache, average Storage Engine | 1.33 ms | 0.33 ms | 75.19% | 4.03x |

| Cache | Original min / max / std dev (total ms) | Upgraded min / max / std dev (total ms) |
| --- | --- | --- |
| Cold | 150.00 / 323.00 / 89.91 | 20.00 / 30.00 / 5.77 |
| Warm | 113.00 / 133.00 / 11.02 | 10.00 / 13.00 / 1.73 |

Reduction = (original average - upgraded average) / original average.
Speedup = original average / upgraded average.

## Changes and interpretation

- Reworked the text-bearing review calculation to use column-level predicates with KEEPFILTERS rather than a whole-fact-table FILTER.
- Retained report-ready review measures and explicit review calendar.
- Simplified repeated prior-month calculations and reduced duplicate visuals; 161 original visual containers became 116 in the upgraded report (45 fewer, approximately 28%). This visual count change is a metadata count, not a measured report-wide latency improvement.
- The monthly review query completed in about 23 ms cold and 12 ms warm after the upgrade, versus about 222 ms cold and 120 ms warm in the original. The local comparison indicates a substantial speedup for this workload, not attribution of the entire difference to any one change.
- Warm versus cold cache timing within one model is a cache-effect comparison; the before-versus-after table compares like cache conditions.

## Upgraded VertiPaq profile

Sizes are decimal MB, converted from the reported bytes. These are in-memory column/table statistics, not PBIX file sizes.

| Table | Rows | Total size (MB) |
| --- | ---: | ---: |
| fact_order | 99,441 | 30.00 |
| dim_customer | 99,441 | 25.45 |
| fact_review | 99,224 | 20.01 |
| fact_payment | 103,886 | 13.05 |
| fact_order_item | 112,650 | 12.61 |
| mart_product_performance_daily | 94,591 | 8.90 |
| dq_results | 33 | 8.53 |

| High-cardinality column | Cardinality | Column size (MB) | Decision |
| --- | ---: | ---: | --- |
| fact_payment[order_id] | 99,440 | 11.32 | Keep relationship key |
| dim_customer[customer_id] | 99,441 | 11.31 | Keep relationship key |
| dim_customer[customer_unique_id] | 96,096 | 11.25 | Keep buyer identity for distinct metrics |
| fact_order[order_purchase_timestamp] | 98,875 | 6.06 | Candidate for future date-grain refinement |
| fact_order_item[order_id] | 98,666 | 5.58 | Keep relationship key |

The data-quality snapshot has 33 rows; this is the observed current snapshot, not the historical 44-rule count documented upstream. Investigate scope and rule-output versions before comparing them.

The model's largest columns are primarily required identifiers. A future integer-surrogate-key migration should be assessed at the warehouse and relationship level; it is not justified solely by this screenshot, especially given the fast benchmark. No claim of measured model-size reduction is made because an original model-size snapshot was not supplied.

## Portfolio summary

> Optimized a Power BI semantic model and benchmarked a monthly customer-review DAX query in DAX Studio: average execution fell from 222.33 ms to 23.33 ms (cold cache) and 120.33 ms to 12.00 ms (warm cache) in a local three-run comparison. Used VertiPaq Analyzer to identify high-cardinality memory drivers while retaining necessary business keys.

For repeatable maintenance, rerun the same query under comparable model/data/cache conditions after material changes. Save anonymized benchmark screenshots if desired; do not publish raw VPAX files or cached source data.
