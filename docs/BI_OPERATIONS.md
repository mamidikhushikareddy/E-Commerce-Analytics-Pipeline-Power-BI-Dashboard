# Product Pulse AI — BI operations & enterprise deployment runbook

## 1. Scope

The Power BI Desktop project is the versioned development artifact. The historical source snapshot is local. PBIP/PBIR/TMDL, Power Query parameters, report controls, review-query benchmark and a static regional RLS role are implemented; the Power BI Service environment is not independently deployed or validated.

Do not rerun the upstream pipeline or schedule a service refresh just to reproduce an already-working historical report. Rebuild upstream outputs only when source data or transformation logic changes.

## 2. Deploy to a licensed Power BI Service workspace (optional)

Use a work/school account with appropriate licensing and permissions. Publishing exposes the imported model data to the chosen workspace; approve the target and access first.

1. From the validated Desktop PBIP, choose **Home > Publish**, then an authorized development workspace (e.g., Product Pulse - Dev).
2. Confirm the report and semantic model exist. Do not overwrite unrelated workspace items.
3. For production, establish separate Dev/Test/Prod workspaces; use deployment pipelines only where the tenant/capacity supports them.
4. In semantic model **Settings**, check **Gateway and cloud connections**, data-source credentials and the `ProjectRoot` parameter. Set the root to a folder on the gateway host containing the files or an approved shared path the gateway identity can read. Local desktop paths do not automatically become accessible from the Service.
5. For local Parquet/CSV files, install and configure an appropriate on-premises data gateway on a reliable host, with authorized access to the source files. Bind each required connection to the semantic model, then use **Refresh now** once to confirm the gateway works.
6. Configure scheduled refresh only when the upstream pipeline actually produces new, approved data. For a historical static demonstration, on-demand refresh is sufficient. Enable semantic model owner refresh-failure notifications.
7. Review access and release approval before distribution. Keep users restricted by RLS in a Viewer/consumer context; do not grant Admin, Member or Contributor merely to view data.

Official references:
- [Publish a report from Desktop](https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-upload-desktop-files)
- [Refresh semantic models created from local files](https://learn.microsoft.com/en-us/power-bi/connect-data/refresh-desktop-file-local-drive)
- [Configure scheduled refresh](https://learn.microsoft.com/en-us/power-bi/refresh-scheduled-refresh)
- [Workspace roles and licensing](https://learn.microsoft.com/en-us/power-bi/collaborate-share/service-roles-new-workspaces)

## 3. Security and access controls

The local demonstration role is `Regional_SP_Demo`:

```dax
dim_customer[customer_state] = "SP"
```

The rule belongs on `dim_customer` only. The role denies independently materialized marts, forecasts, decomposition and DQ tables because they do not all carry reliable regional security keys. These blanks are intentional, not an error. Customer-linked fact tables should follow the customer security filter through the existing active relationships.

Before any real assignment:
- Confirm Desktop **View as** reports only the permitted state and customer-linked totals.
- Confirm that unrelated aggregate data cannot be recovered by visiting other pages, exporting data or querying the semantic model.
- Verify all sensitivity and Build/export permissions with the owner, and confirm role behavior under Service consumer access.
- Do not assign the unvalidated demonstration to real business consumers. A production regional role needs an authorized identity-to-region mapping and properly scoped regional marts.
- Preserve separate roles and least-privilege permissions; RLS is not a substitute for workspace access control or object-level security.

[Microsoft RLS documentation](https://learn.microsoft.com/en-us/power-bi/enterprise/service-admin-rls)

## 4. Maintenance and monitoring

| Frequency / trigger | Owner responsibility | Evidence |
| --- | --- | --- |
| Each upstream source change | Validate schema and metric grain, rerun affected pipeline stages, inspect DQ | Rule output and source version |
| Before refresh | Verify ProjectRoot, files, gateway health and credentials; ensure upstream snapshot is approved | Data-source and gateway status |
| After refresh | Review row counts, current DQ status, key KPIs and forecast data period | Refresh history, DQ page |
| After model/report change | Compare relevant DAX benchmark and model metrics against the documented evidence | DAX Studio summary, Performance Analyzer export as appropriate |
| Monthly, if deployed | Review usage, sharing, Viewer membership, failed refreshes, and semantic model ownership | Usage/access review and refresh history |
| On incident | Investigate, document impact, recover and communicate status | Incident record and resolution |

### Incident playbook

| Symptom | Corrective action |
| --- | --- |
| File not found | Check ProjectRoot and actual required warehouse/marts/analytics/DQ paths. Restore the approved source snapshot; don't recreate visuals. |
| Blank date-dependent sales | Confirm both active purchase-date relationship keys are compatible dates and date scope contains actual orders. |
| Gateway offline / expired credentials | Restore gateway service and authorized data-source connection, then retry once. |
| Critical DQ failure / NO DATA | Stop release, inspect rule evidence, fix upstream cause, refresh only approved data. |
| Warning DQ failures | Assess business impact; record accepted exception and responsible owner. |
| Unexpected KPI movement | Check filters, grain, order count definition, date relationship and snapshot version. |
| Visual or DAX slowdown | Identify expensive visuals with Performance Analyzer and query timings with DAX Studio; inspect VertiPaq cardinality before deleting any field or replacing keys. |
| Forecast stale or misleading | Check snapshot forecast horizon and evaluation period; retrain upstream as needed before model refresh. |
| Report/model regression | Restore last approved PBIP Git commit or known-good backup; reconnect approved source and republish only after issue is resolved. |

## 5. Release controls

- Save the PBIP after local model/visual edits and review the Git diff.
- Keep private source data, cached model files, raw VPAX exports, credentials and tokens outside the repository.
- Commit the report/model definitions, architecture, query definitions and anonymized performance evidence.
- Verify that the DQ rule scope matches the intended release; current snapshot shows 33 rows, whereas historical upstream documentation described 44 rules.
- Use a versioned release note and retain a rollback path.

### Data refresh policy

The project uses Import mode and local historical Parquet/CSV files. Incremental refresh is not configured; a future partitionable database/lakehouse source with a suitable date column and validated refresh design is needed before claiming incremental refresh. Similarly, Dev/Test/Prod promotion, usage monitoring and scheduled refresh remain proposed until exercised in a real authorized tenant.

### Incident record template

| Field | Value |
| --- | --- |
| Incident ID and detected time | |
| Report / semantic model version | |
| Affected dataset, period, KPI or access scope | |
| Severity and owner | |
| Root cause / action taken | |
| Recovery evidence and close time | |

## 6. Performance evidence

See [measured DAX benchmark](../powerbi/performance/PHASE2_BENCHMARK_RESULTS.md). Use the same query, comparable data/slicer scope, and matched cache conditions for subsequent comparisons. Do not claim general 90% report latency improvement: this is a measured local review-query benchmark, not a whole-report Service SLA.
