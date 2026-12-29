# Product Pulse AI
### E-commerce analytics with Python and Power BI

https://app.powerbi.com/groups/me/reports/8ad0fb95-f669-4c5c-8644-20005d3281d0?ctid=d4963ce2-af94-4122-95a9-644e8b01624d&pbi_source=linkShare

I built Product Pulse AI on the Olist Brazilian marketplace data to answer four questions a retail team asks often: what changed, which products and markets drove it, how customers reacted, and whether the numbers can be trusted.

A Python pipeline validates the raw files, builds a Parquet warehouse and analytical marts, and feeds an 11-page Power BI report.

![Product Pulse enterprise architecture](docs/images/product-pulse-enterprise-architecture.png)

## What's in the project

- A redesigned report with 45 fewer visual containers (161 to 116) in the Phase 2 redesign.
- A faster monthly review query: 222 ms down to 23 ms on a cold cache, and 120 ms to 12 ms warm.
- Separate purchase and review calendars, organized DAX measures and explicit distinct counts.
- A sales metric selector, category and year slicers, and product drillthrough.
- A row-level security demonstration for one region (`Regional_SP_Demo`).
- A data trust page that shows rule results and failures next to the business figures.

## Architecture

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

The pipeline also has modules for review sentiment, complaint evidence and LLM-assisted recommendations, which a person reviews before use.

## Report pages

| Page | Decision supported |
| --- | --- |
| Executive Overview | Sales, orders, customers, category contribution and a selectable sales metric |
| Customer Voice | Review volume, satisfaction, low ratings and text coverage |
| Review Diagnostics | Monthly review changes and distributions |
| Product Performance | Category contribution, top products and revenue trends |
| Product Health | Declining and at-risk products, with product drillthrough |
| Customer Performance | Customer lifecycle, status and revenue contribution |
| Market Intelligence | Revenue and orders by ZIP-prefix market |
| Revenue & Business Drivers | Effects of order volume and average order value |
| Executive / Product Pulse | Operating signals and trends |
| Revenue Forecast | Historical forecasts, model evaluation and uncertainty |
| Data Trust & Governance | Data-rule results, warnings and critical failures |

## How the numbers are defined

- Revenue is item price in BRL. Freight is reported separately.
- Orders and customers are counted from orders that have item lines.
- Market customer totals add up monthly counts, so a returning buyer is counted in each month.
- The revenue breakdown reconciles changes arithmetically. It does not assign causes.
- Forecasts are saved model outputs based on historical data.

## Query benchmark

I timed one monthly review query in DAX Studio 3.6.2 on my machine, averaging three cold and three warm runs.

| Average time | Before | After |
| --- | ---: | ---: |
| Cold cache | 222.33 ms | 23.33 ms |
| Warm cache | 120.33 ms | 12.00 ms |
| Storage Engine, cold | 51.33 ms | 7.33 ms |

The query and method are in the [benchmark results](powerbi/performance/PHASE2_BENCHMARK_RESULTS.md).

## Tools

Python 3.11, Pandas, NumPy, PyArrow, YAML, Parquet, Power BI (DAX, Power Query, PBIP, TMDL), DAX Studio, VertiPaq Analyzer and Git.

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

## Running it

1. Download the [Olist dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) into `data/raw/`.
2. Run the pipeline as described in the [runbook](docs/RUNBOOK.md).
3. Open `Product_Pulse_AI.pbip` in Power BI Desktop.
4. Set the `ProjectRoot` parameter to the folder that contains `data/` and `outputs/`, then refresh.

Release steps and troubleshooting are in [BI Operations](docs/BI_OPERATIONS.md).

## Author

Mamidi Khushika Reddy · [GitHub](https://github.com/mamidikhushikareddy)
