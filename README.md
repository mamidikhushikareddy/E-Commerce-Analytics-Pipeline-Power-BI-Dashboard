# Product Pulse AI
### Governed E-Commerce Analytics Pipeline & Enterprise-Ready Power BI Reporting

Product Pulse AI transforms historical Olist marketplace data into validated retail intelligence. It helps business leaders answer **what changed, which products and markets contributed, how customers responded, and how much confidence to place in the data**.

The project combines a Python data pipeline, dimensional Parquet warehouse, analytical marts, review evidence and forecasting with an interactive Power BI semantic model. The enhanced BI layer is version-controlled as a Power BI Project (PBIP), with documented performance measurements, a demonstration security role, and a maintenance/release workflow.

> **Status:** desktop BI upgrade completed with a local historical snapshot; production Power BI Service deployment, refresh gateway, access assignment and production monitoring require an appropriately licensed tenant and validated deployment.

![Product Pulse enterprise architecture](docs/images/product-pulse-enterprise-architecture.png)

## Results and differentiators

| Area | Outcome |
| --- | --- |
| Business reporting | 11 existing report pages preserved and redesigned |
| Visual workload | 161 → 116 containers in the Phase 2 metadata snapshot (45 fewer, ~28%); later interactive controls are additional |
| Query performance | Monthly review query averaged 222.33 → 23.33 ms cold and 120.33 → 12.00 ms warm in DAX Studio |
| Semantic model | Dedicated purchase/review calendars, corrected purchase-date type, DAX measure folders and explicit distinct-count KPIs |
| Portability | One `ProjectRoot` Power Query parameter for external source paths |
| Interactivity | Dynamic Sales Metric field parameter, category/year slicers, product-ID drillthrough; reset/navigation controls configured through the Desktop workflow |
| Security | `Regional_SP_Demo` static RLS demonstration; independent marts denied rather than exposing unrestricted national aggregates |
| Operations | Versioned report/model metadata, data trust page, performance benchmark and BI maintenance runbook |

## Architecture and business purpose

```mermaid
flowchart LR
  A[Olist historical CSVs] --> B[Validation and typed staging]
  B --> C[Parquet dimensional warehouse]
  C --> D[Product, customer, market marts]
  D --> E[Revenue bridge and forecast]
  C --> F[Review evidence and measures]
  C --> G[Power BI semantic model]
  D --> G
  E --> G
  F --> G
  B --> H[Rule-level DQ evidence]
  H --> G
  G --> I[Interactive decision-support report]
  I --> J[Retail, product and CX decisions]
  K[PBIP Git + DAX Studio + RLS] -. governance .-> G
  K --> L[Controlled release and refresh workflow]
  L -. tenant dependent .-> I
```

The existing upstream project includes sentiment, complaint-evidence and AI-assisted reasoning modules. The current report's Customer Voice pages use imported review-rating/text-coverage measures; live AI inference is not required for the report to work. AI-assisted recommendations remain subject to human review.

## Business dashboard

| Page | Decision supported |
| --- | --- |
| Executive Overview | Sales, distinct item orders and customers, category contribution, dynamic sales metric |
| Customer Voice | Review volume, satisfaction, low-rating and text coverage signals |
| Review Diagnostics | Month-level review changes and distributions |
| Product Performance | Category contribution, top products and revenue trends |
| Product Health | Product-ID drillthrough, revenue decline and product risk |
| Customer Performance | Customer lifecycle/status and revenue contribution |
| Market Intelligence | Revenue and order activity by ZIP-prefix market |
| Revenue & Business Drivers | Changes associated with order volume and average order value |
| Executive / Product Pulse | Operating signals and trend monitoring |
| Revenue Forecast | Historical forecast outputs, model evaluation and uncertainty |
| Data Trust & Governance | Data-rule results, warning/critical failures and investigation |

### Metric contracts

- Revenue denotes merchandise item-price revenue; freight is separately reported. Currency is BRL.
- Orders with items count distinct orders represented in item lines; customers with items count distinct buyers associated with those orders.
- Summed market customer counts are customer-month occurrences, not unique buyers across multiple months.
- Revenue decomposition is an arithmetic reconciliation, not causal attribution.
- Forecasts are historical stored model outputs, not live predictions.
- DQ status distinguishes no data, failures, warnings and pass; affected rule-record hits can overlap.

## Measured performance

The same monthly review-text coverage query was benchmarked in DAX Studio 3.6.2 under three cold and three warm runs per model.

| Metric | Original PBIX | Upgraded PBIP | Reduction |
| --- | ---: | ---: | ---: |
| Cold-cache average | 222.33 ms | 23.33 ms | 89.51% |
| Warm-cache average | 120.33 ms | 12.00 ms | 90.03% |
| Cold Storage Engine average | 51.33 ms | 7.33 ms | 85.72% |

This was a small user-executed local benchmark of one DAX query, not a guarantee of report-wide or Service latency. The two models' row-by-row output equivalence and machine load were not independently verified. The full recorded methodology, query, numbers and VertiPaq evidence are in [benchmark results](powerbi/performance/PHASE2_BENCHMARK_RESULTS.md).

VertiPaq Analyzer identified high-cardinality identifiers as the principal memory consumers. Required order/customer relationships and buyer identifiers were retained rather than performing an unjustified warehouse-key migration. A before/after model-size reduction was not measured.

## Technical stack

| Layer | Tools |
| --- | --- |
| Ingestion and transformation | Python 3.11, Pandas, NumPy, PyArrow, YAML |
| Storage/modeling | CSV, Parquet, dimensional facts and dimensions, analytical marts |
| BI | Power BI Desktop, Power Query M, DAX, PBIP, PBIR, TMDL |
| Performance diagnostics | DAX Studio, Server Timings, Benchmark, VertiPaq Analyzer, Performance Analyzer |
| Security and operations | RLS demonstration, source parameters, Git, release/refresh incident runbook |
| Upstream analytics | Review sentiment, complaint evidence, forecasting and optional LLM reasoning |
| Quality | Rule-based validation, metric contracts, static PBIR audit |

## Repository layout

```text
.
├── configs/                          # Pipeline and quality rules
├── docs/
│   ├── ARCHITECTURE.md                # Baseline architecture and grains
│   ├── BI_PHASE2.md                   # Phase 2 implementation
│   ├── BI_OPERATIONS.md               # Final operational/deployment runbook
│   └── images/                       # Architecture and optional report screenshots
├── powerbi/
│   ├── Product_Pulse_AI.pbix          # Original report / fallback, if retained
│   ├── Product_Pulse_AI/              # Exported PBIP project
│   │   ├── Product_Pulse_AI.pbip
│   │   ├── Product_Pulse_AI.Report/
│   │   └── Product_Pulse_AI.SemanticModel/
│   ├── performance/
│   │   ├── queries/
│   │   ├── PHASE2_BENCHMARK.md
│   │   └── PHASE2_BENCHMARK_RESULTS.md
│   └── themes/
├── scripts/
│   └── recover_powerbi_sources.py     # Optional historical import recovery
├── src/                               # Reusable pipeline modules
├── tests/                             # Existing tests
├── pyproject.toml
└── README.md
```

Paths for PBIP may vary depending on where the project was exported. Local source files under `data/` and `outputs/`, local .pbi cache, raw VPAX and credentials are not required in Git.

## Open and maintain the report

1. Install Power BI Desktop and optionally DAX Studio 3.4+.
2. Make the processed historical source files available locally (see below).
3. Open the upgraded `Product_Pulse_AI.pbip`.
4. Set **Home → Transform data → Edit parameters → ProjectRoot** to the folder containing `data/` and `outputs/`. Do not use the PBIP folder as the data root unless it is also the pipeline root.
5. Refresh locally. Review the Data Trust page and investigate new critical or warning results before release.

### Data provenance and reproduction

The source is the [Olist Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), containing nine historical CSV datasets (primarily 2016–2018). Obtain the original files according to the provider's terms; place them in `data/raw/` for a full pipeline reproduction.

The original project has Python pipeline entry points for quality checks, staging, warehouse and marts. Consult [the pipeline runbook](docs/RUNBOOK.md) for dependencies, forecasts and optional AI stages. The current BI upgrade recovered the imported historical snapshot from the original PBIX via DAX Studio Parquet exports when the original local source files were unavailable; it did **not** rerun the full pipeline. The recovery utility in `scripts/` restores the exact source schema required by the report, not the original raw dataset.

The recovered DQ source uses `outputs/data_quality/dq_results.csv`, while the upstream pipeline may write `data/processed/quality/dq_results.csv`. Verify which file is authoritative before changing the query. The current VertiPaq screenshot shows 33 DQ rows; earlier upstream documentation reported 44 rules. Do not interpret these as directly comparable without confirming scope and version.

## Enterprise deployment and maintenance

- **Implemented locally:** PBIP source model/report, parameterized data sources, dynamic field parameter, product drillthrough, benchmarked DAX refactor and a regional RLS demonstration.
- **Tenant-dependent design:** separate Dev/Test/Prod workspaces and deployment pipelines where licensed, gateway-connected import refresh, Viewer access and assigned security roles, refresh history and alerts, usage monitoring, rollback.
- **Not enabled or validated in production:** actual Service deployment, production dynamic RLS, scheduled refresh, incremental refresh and capacity-specific features.

See [BI Operations](docs/BI_OPERATIONS.md) for the deployment checklist, incident triage, refresh policy and release controls.

## Limitations

- This is a historical analytics and BI portfolio project, not a live enterprise production system.
- A local RLS demonstration is not a production authorization design; the aggregated marts do not all have a secure regional key.
- Data freshness depends on the upstream pipeline and source snapshot. Refresh alone does not retrain the historical forecast.
- User-reported local interaction fixes are retained in the saved Desktop project; Service behavior remains tenant-dependent.
- No financial business impact or production latency guarantee is claimed.

## Author

**Mamidi Khushika Reddy** · [GitHub](https://github.com/mamidikhushikareddy)
