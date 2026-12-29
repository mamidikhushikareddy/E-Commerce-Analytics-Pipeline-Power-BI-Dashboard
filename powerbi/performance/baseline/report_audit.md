# Static Power BI report audit

Report: `Product_Pulse_AI.pbix`
Pages: **11** · visuals: **161** · cards: **87**
Distinct measure references: **84** · visual-referenced entities: **13**
PBIX file size: 41.38 MiB

## Page inventory

| Page | Visuals | Cards | Slicers | Drillthrough |
|---|---:|---:|---:|---|
| Executive Overview | 9 | 6 | 1 | No |
| Customer Voice | 10 | 5 | 1 | No |
| Review Diagnostics | 9 | 2 | 1 | No |
| Product Performance | 21 | 10 | 2 | No |
| Product Health | 8 | 3 | 0 | Yes |
| Customer Performance | 20 | 9 | 2 | No |
| Market Intelligence | 17 | 9 | 1 | No |
| Revenue & Business Drivers | 10 | 5 | 0 | No |
| Executive / Product Pulse | 26 | 20 | 0 | No |
| Revenue Forecast | 16 | 10 | 1 | No |
| Data Trust & Governance | 15 | 8 | 0 | No |

## Findings to investigate

High: 3 · Medium: 15. Findings identify review candidates, not tested defects.

| Severity | Page | Finding | Detail | Visual ID(s) |
|---|---|---|---|---|
| high | Executive Overview | IDENTIFIER_AGGREGATION_REF | Identifier/date field dim_review_date.year has query reference Sum(dim_review_date.year); inspect summarization in Desktop. | c0be7855d58c42e36a51 |
| medium | Product Performance | VISUAL_DENSITY | 21 visual containers exceed the configurable 15-visual review threshold; benchmark before consolidation. |  |
| high | Product Health | MEASURE_DRILLTHROUGH | Drillthrough binds measure mart_product_performance_daily.Current Product Revenue Change MoM; validate source context and prefer a stable entity key when appropriate. |  |
| medium | Customer Performance | CANVAS_OVERFLOW | tableEx exceeds the 1920 × 1080 canvas (2 px tolerance). | d72f34f14df2a77865c1 |
| medium | Customer Performance | VISUAL_DENSITY | 20 visual containers exceed the configurable 15-visual review threshold; benchmark before consolidation. |  |
| high | Market Intelligence | IDENTIFIER_AGGREGATION_REF | Identifier/date field mart_market_performance_monthly.customer_zip_code_prefix has query reference Sum(mart_market_performance_monthly.customer_zip_code_prefix); inspect summarization in Desktop. | 0a489e3eee5402674d62 |
| medium | Market Intelligence | VISUAL_DENSITY | 17 visual containers exceed the configurable 15-visual review threshold; benchmark before consolidation. |  |
| medium | Revenue & Business Drivers | DUPLICATE_CARD_BINDING | 2 cards use the same measure binding (revenue_decomposition_monthly.Revenue Change); compare filters and remove redundant cards if equivalent. | 8dbd9e957bff9d353af5, 926f659fea1fbffff43c |
| medium | Executive / Product Pulse | VISUAL_DENSITY | 26 visual containers exceed the configurable 15-visual review threshold; benchmark before consolidation. |  |
| medium | Revenue Forecast | NONADDITIVE_AGGREGATION_REF | Sum(revenue_forecast_evaluation.wape) may aggregate a non-additive rate or evaluation metric; verify grain and denominator. | 5389a0c8d66e8304ce8d |
| medium | Revenue Forecast | NONADDITIVE_AGGREGATION_REF | Sum(revenue_forecast_evaluation.mae) may aggregate a non-additive rate or evaluation metric; verify grain and denominator. | 5389a0c8d66e8304ce8d |
| medium | Revenue Forecast | NONADDITIVE_AGGREGATION_REF | Sum(revenue_forecast_evaluation.rmse) may aggregate a non-additive rate or evaluation metric; verify grain and denominator. | 5389a0c8d66e8304ce8d |
| medium | Revenue Forecast | NONADDITIVE_AGGREGATION_REF | Sum(revenue_forecast_evaluation.bias) may aggregate a non-additive rate or evaluation metric; verify grain and denominator. | 5389a0c8d66e8304ce8d |
| medium | Revenue Forecast | DUPLICATE_CARD_BINDING | 2 cards use the same measure binding (revenue_forecast_monthly.Forecast Horizon Months); compare filters and remove redundant cards if equivalent. | 42b66c662125166a5b7d, de6b150c71d7ccbce27b |
| medium | Revenue Forecast | DUPLICATE_CARD_BINDING | 2 cards use the same measure binding (revenue_forecast_monthly.Latest Forecast Revenue); compare filters and remove redundant cards if equivalent. | 7364d60d90aeb0b7366d, b57cc2cb337841b4f954 |
| medium | Revenue Forecast | VISUAL_DENSITY | 16 visual containers exceed the configurable 15-visual review threshold; benchmark before consolidation. |  |
| medium | Data Trust & Governance | NONADDITIVE_AGGREGATION_REF | Sum(dq_results.affected_pct) may aggregate a non-additive rate or evaluation metric; verify grain and denominator. | 0079fac6dfad78b67186 |
| medium | Data Trust & Governance | NONADDITIVE_AGGREGATION_REF | Sum(dq_results.affected_pct) may aggregate a non-additive rate or evaluation metric; verify grain and denominator. | da00df51821dae9853d0 |

## Diagram entities

`Measures (2)`, `dim_category`, `dim_customer`, `dim_date`, `dim_product`, `dim_review_date`, `dim_seller`, `dq_results`, `fact_order`, `fact_order_item`, `fact_payment`, `fact_review`, `mart_customer_performance_monthly`, `mart_market_performance_monthly`, `mart_product_performance_daily`, `revenue_decomposition_monthly`, `revenue_forecast_evaluation`, `revenue_forecast_monthly`

## Report bindings

`Measures (2)`, `dim_category`, `dim_date`, `dim_product`, `dim_review_date`, `dq_results`, `fact_review`, `mart_customer_performance_monthly`, `mart_market_performance_monthly`, `mart_product_performance_daily`, `revenue_decomposition_monthly`, `revenue_forecast_evaluation`, `revenue_forecast_monthly`

Accessible bookmark definitions: 0.

## Limitations

- Static metadata only: no DAX evaluation, relationship/cardinality validation, or security validation.
- Query reference strings can retain aggregate-looking names; confirm effective summarization in Power BI Desktop.
- Density, bounding-box overlap, and duplicate bindings are review heuristics, not runtime performance results.
- Diagram entities and visual references are not a complete semantic model inventory.
- Bookmark counts reflect accessible enhanced-PBIR definition files, not user-created personal bookmarks.
