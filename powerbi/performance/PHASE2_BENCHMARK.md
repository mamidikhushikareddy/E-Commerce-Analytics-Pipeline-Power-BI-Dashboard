# DAX Studio / Power BI performance evidence

## Metadata comparison

| Metric | Original PBIP | Phase 2 |
| --- | ---: | ---: |
| Pages | 11 | 11 |
| Visual containers | 161 | 116 |
| Reduction | — | 45 (27.95%) |
| Import source paths | 17 literal paths | 1 reusable ProjectRoot parameter |
| RLS roles | 0 | 1 unassigned demonstration |
| Additional DAX measures | — | 3 |

Visual count is a static proxy for report workload. This is **not** a measured latency reduction. Existing report / model bindings are retained where required, and redundant KPI duplicates were removed from the report (not from the model). Model cache and data are not included in the patch.

## Capture performance evidence once on the Windows machine

1. Open the upgraded PBIP in Power BI Desktop. In **View > Performance Analyzer**, Start recording, Refresh visuals, and export the JSON to `powerbi/performance/baseline/phase2-performance-analyzer.json`. Capture the same page and filter scope in the original report only if comparing before/after.
2. Launch DAX Studio, choose the running Power BI Desktop model, enable Server Timings and Query Plan; run the existing queries and the new 09–12 files. If capturing a benchmark, run the *same* query on original vs upgraded models, using the same filters and comparable cold/warm cache conditions. Record total duration, formula engine and storage engine duration, storage engine queries and result row count. Run query 09 only on upgraded model; use query 01 for before/after common measures.
3. In DAX Studio, use **View Metrics** / VertiPaq Analyzer, export a .vpax snapshot (contain metadata, review before exposing publicly). Sort columns by size/cardinality, identify unused high-cardinality attributes, verify dependencies before removal. Turn off auto date/time in Desktop's Current File > Data Load only after confirming the report uses explicit calendar columns; the hidden local date tables were deliberately preserved in the external edit.

Never claim the model is faster until these results are measured. Do not commit .vpax, live cache, user credentials, raw data or refresh logs with personal data.
