# Product Pulse AI — Performance Engineering Lab

## Status

- Completed in Phase 1: static inventory of original PBIX (11 pages, 161 visuals, 84 distinct measure references, 18 review candidates).
- Prepared: eight DAX queries using confirmed visual-binding names for comparison.
- Not measured: DAX server timings, model storage size, refresh time, RLS behavior or visual interaction latency.
- The queries have been checked against report binding metadata, not executed against the compressed semantic model. Validate each query in Desktop/DAX Studio before collecting baselines.

## Before changing the report

1. Keep the original PBIX unchanged. Open a copy in Power BI Desktop.
2. Record report version, Desktop and DAX Studio versions, CPU/RAM, model version, source snapshot, refresh state and filter selections.
3. Open DAX Studio and connect to the running Desktop model; use View Metrics to capture a VPAX baseline. Record actual table and column sizes, cardinality and encoding. Prioritize based on this evidence.
4. In Power BI Desktop Performance Analyzer, start recording and refresh visuals on these pages: Executive / Product Pulse, Product Performance, Customer Performance, Market Intelligence, Revenue Forecast. Repeat the same interaction (for example, selecting 2017 in the correct date slicer) with equivalent filter states.
5. Export Performance Analyzer logs and copy the DAX query of slow visuals. The provided eight queries complement, not replace, those captured visual queries.
6. For each query, verify its returned rows/values first. Run DAX Studio benchmarking with 10 cold-cache and 10 warm-cache executions on the isolated local model. Export raw timings and record server timing, Formula Engine/Storage Engine metrics where available, plus query plan and cache observations. Cache clearing is for the isolated baseline, not shared production.
7. Save the local report as a Power BI Project (PBIP), preserving the original PBIX. Store the report and model definitions under source control.

## Query scenarios

| Query | Business check | Performance focus |
|---|---|---|
| 01_executive_kpis.dax | Revenue, orders, customers, freight and AOV | Baseline total evaluation |
| 02_product_monthly.dax | Revenue trend and MoM logic | Time intelligence |
| 03_product_ranking.dax | Product ranking and contribution | TOPN, high-cardinality filter cost |
| 04_market_ranking.dax | ZIP-level revenue and order ranking | Correct grouping by identifier |
| 05_customer_voice.dax | Review volume, score, text coverage | Review-date context |
| 06_revenue_bridge.dax | Revenue change reconciles with components | Driver calculations |
| 07_forecast.dax | Actual, forecast and interval by month | Forecast model reporting |
| 08_data_trust.dax | Rule and severity totals | Operational health |

The sample DAX queries reproduce common measure shapes using the exact names visible in metadata, not every visual filter. For equivalent before/after runtime comparison, use the same queries, same rows, same data snapshot and same cache conditions. The text-based month ordering in examples is a deterministic export sort, not a chronological visual sort; use a validated numeric sorting key for presentation.

## Baseline/optimized evidence

Place approved, redacted artifacts in working files locally (do not commit sensitive model data, raw data or credentials):

- baseline/model_metrics.vpax
- baseline/visual_timings.json
- baseline/query_timings.csv
- optimized/model_metrics.vpax
- optimized/visual_timings.json
- optimized/query_timings.csv

Only the static audit JSON/Markdown is included in this upgrade. User must produce runtime files with Desktop/DAX Studio.

| Metric | Baseline | Optimized | Change |
|---|---|---|---|
| PBIX file size | 41.38 MiB | Not measured | TBD |
| VertiPaq model size | Not measured | Not measured | TBD |
| Cold query median and p95 | Not measured | Not measured | TBD |
| Warm query median and p95 | Not measured | Not measured | TBD |
| Slowest visual duration | Not measured | Not measured | TBD |
| Model refresh elapsed time | Not measured | Not measured | TBD |
| KPI result parity | Not tested | Not tested | TBD |

Improvement = (baseline - optimized) / baseline × 100 for lower-is-better metrics with a positive baseline. Keep server query duration separate from visual rendering and full interaction latency. Record the raw evaluation results before calculating improvements.

## Prioritization

1. Confirm ZIP/year field summarization and drillthrough semantics.
2. Reduce dense executive view by retaining a small set of meaningful KPIs and a shared period selector; move product detail into drillthrough and dynamic measure selections.
3. Compare VPAX high-cardinality columns, unused columns, local auto-date tables and storage modes. Do not assume geography dominates the imported model.
4. Audit DAX filter context and replace expensive expressions only if result parity is demonstrated.
5. Validate metric definitions and cache-state-controlled benchmarks; then decide the next optimization based on observed bottlenecks.
6. Re-run static PBIR audit after modifications, compare findings and rerun runtime tests.

Service and local file refresh depend on source connectivity, roles and licenses. Incremental refresh must be evaluated on a genuinely compatible date-partitioned or foldable source; this historical dataset may be best kept in Import mode.

## References

- https://daxstudio.org/docs/features/run-benchmark/
- https://daxstudio.org/docs/features/traces/server-timings-trace/
- https://learn.microsoft.com/power-bi/create-reports/performance-analyzer
- https://learn.microsoft.com/power-bi/transform-model/desktop-tmdl-view
