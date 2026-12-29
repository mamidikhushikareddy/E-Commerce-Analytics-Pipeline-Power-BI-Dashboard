# Product Pulse AI — Architecture and business purpose

**Purpose:** a governed e-commerce intelligence platform helping retail leaders, product managers and customer experience teams understand performance, revenue drivers, customer signals and forecast uncertainty, while BI operators assess data trust.

![Commerce intelligence architecture](images/product-pulse-architecture.png)

Blue/teal/purple components describe capabilities present in source or existing report metadata; orange dashed components are planned. This is not a claim that end-to-end refresh or enterprise deployment has been verified. The green Phase 1 static audit is implemented and tested.

## Editable data-flow diagram

```mermaid
flowchart TD
    subgraph ING["1 · Source and validation"]
        RAW["Olist: 9 historical CSVs"] --> DQ["44 data quality rules"]
        RAW --> ST["Typed staging · 9 datasets"]
        DQ --> DQF["Rule evidence and severity"]
    end
    subgraph WAREHOUSE["2 · Curated data"]
        ST --> W["Parquet warehouse · 4 facts · 6 dimensions"]
        W --> PR["Product daily mart"]
        W --> CU["Customer monthly mart"]
        W --> MK["Market monthly mart"]
        W --> PM["Product-market monthly mart"]
    end
    subgraph INTELLIGENCE["3 · Business intelligence and evidence"]
        PR --> RB["Revenue bridge · order volume and AOV"]
        CU --> RB
        MK --> RB
        PM --> RB
        MK --> FC["Forecast · evaluation and uncertainty"]
        CU --> SIGNAL["Customer signals and evidence"]
        SIGNAL --> AI["Decision queue and grounded reasoning · human review"]
        ST --> CV["Review sentiment and complaint evidence"]
    end
    subgraph BI["4 · Semantic model and reports"]
        W --> SEM["Power BI · saved diagram: 18 entities"]
        PR --> SEM
        CU --> SEM
        MK --> SEM
        RB --> SEM
        FC --> SEM
        DQF --> SEM
        SEM --> REPORT["11 report pages · 161 visuals"]
        REPORT --> DEC["Retail leaders / product / CX · investigate and prioritize"]
        REPORT --> AUDIT["NEW: Static report audit · 18 findings"]
        CV -.-> EXT["Planned: sentiment and AI evidence report"]
        AI -.-> EXT
        EXT -.-> DEC
    end
    subgraph GOV["5 · Target enterprise release and maintenance"]
        DEV["PBIP · TMDL · Git"] --> TEST["DAX Studio · KPI · RLS tests"]
        TEST --> GATE{"Release approval and critical DQ gate"}
        GATE -->|Approved| SVC["Power BI Service · access · refresh"]
        GATE -->|Critical failure| HOLD["Retain last approved release"]
        SVC --> OPS["Monitoring · incidents · rollback · usage"]
        OPS --> DEV
    end
    DQF -.-> GATE
    AUDIT -.-> TEST
    OPS -.-> DQ
    SVC -.-> DEC

    classDef existing fill:#E0F2FE,stroke:#0284C7,color:#0F172A
    classDef insight fill:#CCFBF1,stroke:#0D9488,color:#134E4A
    classDef planned fill:#FFF7ED,stroke:#EA580C,color:#7C2D12,stroke-dasharray: 5 3
    class RAW,DQ,ST,DQF,W,PR,CU,MK,PM existing
    class RB,FC,SIGNAL,AI,CV,SEM,REPORT,DEC,AUDIT insight
    class DEV,TEST,GATE,HOLD,SVC,OPS,EXT planned
```

## Warehouse grain (verified against configs/warehouse_mapping.yaml)

| Object | Grain | Key / guardrail |
|---|---|---|
| fact_order | Order | order_id |
| fact_order_item | Order-item line | order_id + order_item_id |
| fact_payment | Payment sequence per order | order_id + payment_sequential |
| fact_review | Review record per order | review_id + order_id |
| dim_customer | Customer-order identifier | customer_id; customer_unique_id represents a person across purchases |
| dim_product | Product | product_id |
| dim_seller | Seller | seller_id |
| dim_category | Category translation | product_category_name |
| dim_date | Calendar date | date |
| dim_geography | Geolocation observation | No declared unique business key; do not assume ZIP prefix is unique |

Configuration specifies 4 facts and 6 dimensions. The historical README counts sum to 1,552,483, including 1,000,163 geolocation observations; the uploaded archive does not contain the generated Parquet files, so these counts were not re-measured.

## Analytical marts and metric contracts

- Product daily: date × product; revenue uses item price. Payments and reviews are intentionally excluded from the revenue join to prevent fan-out.
- Customer monthly: month × customer_unique_id; order and lifecycle metrics.
- Market monthly: month × customer ZIP prefix; postal code is an identifier, not a measure.
- Product-market monthly: verify full key against its mart contract before aggregation.
- Revenue bridge: explains arithmetic components of month-over-month revenue change; not causal proof.
- Forecast: historical actuals, forecast and uncertainty, model selection and evaluation. September 2018 is a known partial period.
- Review data vs text evidence: review-rating measures are bound in the existing report. Sentiment/complaint and AI reasoning modules exist upstream, but their use in existing report visuals is not established.

## Design decisions and operational guardrails

1. Never attach order-item, payment and review facts directly at mismatched grains. Validate metric reconciliation and relationship cardinality.
2. Distinct orders and customers are non-additive over overlapping product/day/month grains: use a detailed fact or a verified measure rather than summing distinct counts across overlapping groups.
3. Keep purchase-date and review-date filters distinct. Validate cross-page interaction and the semantics of period comparisons.
4. Core business reports must work if the optional AI step is unavailable. AI-generated evidence remains subject to human review.
5. Optimize based on VPAX evidence, not warehouse row counts. The saved model diagram does not list dim_geography; the warehouse's million geography rows are not evidence of Power BI model memory usage.
6. Version PBIP, PBIR and TMDL definitions. Test and approve before promoting reports; retain a known-good release.
7. Record source coverage separately from last successful refresh, and distinguish historic data from current processing.
8. Verify service licenses, roles, workspace configuration, refresh source connectivity and deployment capability before claiming enterprise deployment complete.

See [Phase 1 implementation guide](BI_PHASE1.md) and [performance lab](../powerbi/performance/README.md).
