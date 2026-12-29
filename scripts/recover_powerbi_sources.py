"""Recover the source files used by Product Pulse AI from an exported, cached PBIX.
This is a historical snapshot, not a raw Olist pipeline regeneration.
Usage: python scripts/recover_powerbi_sources.py <DAX Studio export folder>
Run from the Product_Pulse repository root. Requires pyarrow.
"""
import argparse
import csv
import re
from pathlib import Path
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

# Derived from the original imported TMDL model. Calculated and Power Query
# generated fields are excluded so the original transformations can recreate them.
TABLES = {'dim_category': ('data/processed/warehouse',
                  [('product_category_name', 'string'), ('product_category_name_english', 'string')]),
 'dim_customer': ('data/processed/warehouse',
                  [('customer_id', 'string'),
                   ('customer_unique_id', 'string'),
                   ('customer_zip_code_prefix', 'int64'),
                   ('customer_city', 'string'),
                   ('customer_state', 'string')]),
 'dim_date': ('data/processed/warehouse',
              [('date', 'dateTime'),
               ('year', 'int64'),
               ('quarter', 'int64'),
               ('month', 'int64'),
               ('month_name', 'string'),
               ('day', 'int64'),
               ('day_of_week', 'int64'),
               ('day_name', 'string'),
               ('week_of_year', 'int64')]),
 'dim_product': ('data/processed/warehouse',
                 [('product_id', 'string'),
                  ('product_category_name', 'string'),
                  ('product_name_length', 'int64'),
                  ('product_description_length', 'int64'),
                  ('product_photos_qty', 'int64'),
                  ('product_weight_g', 'double'),
                  ('product_length_cm', 'double'),
                  ('product_height_cm', 'double'),
                  ('product_width_cm', 'double')]),
 'dim_seller': ('data/processed/warehouse',
                [('seller_id', 'string'),
                 ('seller_zip_code_prefix', 'int64'),
                 ('seller_city', 'string'),
                 ('seller_state', 'string')]),
 'dq_results': ('outputs/data_quality',
                [('rule_id', 'string'),
                 ('status', 'string'),
                 ('total_records', 'int64'),
                 ('affected_records', 'int64'),
                 ('affected_pct', 'double'),
                 ('evaluator', 'string'),
                 ('dataset', 'string'),
                 ('domain', 'string'),
                 ('name', 'string'),
                 ('severity', 'string'),
                 ('description', 'string')]),
 'fact_order': ('data/processed/warehouse',
                [('order_id', 'string'),
                 ('customer_id', 'string'),
                 ('order_status', 'string'),
                 ('order_purchase_timestamp', 'dateTime'),
                 ('order_approved_at', 'dateTime'),
                 ('order_delivered_carrier_date', 'dateTime'),
                 ('order_delivered_customer_date', 'dateTime'),
                 ('order_estimated_delivery_date', 'dateTime')]),
 'fact_order_item': ('data/processed/warehouse',
                     [('order_id', 'string'),
                      ('order_item_id', 'int64'),
                      ('product_id', 'string'),
                      ('seller_id', 'string'),
                      ('shipping_limit_date', 'dateTime'),
                      ('price', 'double'),
                      ('freight_value', 'double')]),
 'fact_payment': ('data/processed/warehouse',
                  [('order_id', 'string'),
                   ('payment_sequential', 'int64'),
                   ('payment_type', 'string'),
                   ('payment_installments', 'int64'),
                   ('payment_value', 'double')]),
 'fact_review': ('data/processed/warehouse',
                 [('review_id', 'string'),
                  ('order_id', 'string'),
                  ('review_score', 'int64'),
                  ('review_comment_title', 'string'),
                  ('review_comment_message', 'string'),
                  ('review_creation_date', 'dateTime'),
                  ('review_answer_timestamp', 'dateTime')]),
 'mart_customer_performance_monthly': ('data/processed/marts',
                                       [('month', 'dateTime'),
                                        ('customer_unique_id', 'string'),
                                        ('order_count', 'int64'),
                                        ('item_line_count', 'int64'),
                                        ('revenue', 'double'),
                                        ('freight_value', 'double'),
                                        ('avg_order_value', 'double'),
                                        ('first_purchase_month', 'dateTime'),
                                        ('customer_status', 'string')]),
 'mart_market_performance_monthly': ('data/processed/marts',
                                     [('month', 'dateTime'),
                                      ('customer_zip_code_prefix', 'int64'),
                                      ('order_count', 'int64'),
                                      ('item_line_count', 'int64'),
                                      ('customer_count', 'int64'),
                                      ('revenue', 'double'),
                                      ('freight_value', 'double'),
                                      ('avg_order_value', 'double'),
                                      ('revenue_per_customer', 'double'),
                                      ('avg_freight_per_order', 'double')]),
 'mart_product_performance_daily': ('data/processed/marts',
                                    [('date', 'dateTime'),
                                     ('product_id', 'string'),
                                     ('product_category_name', 'string'),
                                     ('product_category_name_english', 'string'),
                                     ('item_line_count', 'int64'),
                                     ('order_count', 'int64'),
                                     ('customer_count', 'int64'),
                                     ('revenue', 'double'),
                                     ('freight_value', 'double'),
                                     ('gross_merchandise_value', 'double'),
                                     ('avg_item_price', 'double')]),
 'revenue_decomposition_monthly': ('data/processed/analytics',
                                   [('month', 'dateTime'),
                                    ('revenue', 'double'),
                                    ('freight_value', 'double'),
                                    ('order_count', 'int64'),
                                    ('customer_count', 'int64'),
                                    ('avg_order_value', 'double'),
                                    ('revenue_per_customer', 'double'),
                                    ('revenue_change', 'double'),
                                    ('order_count_change', 'double'),
                                    ('avg_order_value_change', 'double'),
                                    ('order_volume_effect', 'double'),
                                    ('avg_order_value_effect', 'double')]),
 'revenue_forecast_evaluation': ('data/processed/analytics',
                                 [('model', 'string'),
                                  ('mae', 'double'),
                                  ('rmse', 'double'),
                                  ('wape', 'double'),
                                  ('bias', 'double'),
                                  ('selected', 'boolean'),
                                  ('holdout_size', 'int64'),
                                  ('training_observation_count', 'int64'),
                                  ('evaluation_start_month', 'dateTime'),
                                  ('evaluation_end_month', 'dateTime')]),
 'revenue_forecast_monthly': ('data/processed/analytics',
                              [('month', 'dateTime'),
                               ('actual_revenue', 'double'),
                               ('forecast_revenue', 'double'),
                               ('lower_bound', 'double'),
                               ('upper_bound', 'double'),
                               ('forecast_type', 'string')])}

TYPES = {
    "string": pa.string(),
    "int64": pa.int64(),
    "double": pa.float64(),
    "dateTime": pa.timestamp("ms"),
    "boolean": pa.bool_(),
}

def column_name(name):
    # Recognize simple, [column] and Table[column] export headers.
    match = re.search(r"\[([^\]]+)\]$", name)
    return (match.group(1) if match else name).casefold()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export_folder", type=Path)
    args = parser.parse_args()
    root = Path.cwd()
    if not (root / "powerbi").is_dir():
        raise SystemExit("Run from the Product_Pulse project root, containing powerbi.")
    src = args.export_folder.resolve()
    if not src.is_dir():
        raise SystemExit(f"Export folder not found: {src}")
    sources = {f.stem.casefold(): f for f in src.glob("*") if f.is_file() and f.suffix.lower() == ".parquet"}
    missing = [table for table in TABLES if table.casefold() not in sources]
    if missing:
        raise SystemExit("Missing exported Parquet tables: " + ", ".join(missing))
    ready = []
    for name, (subfolder, columns) in TABLES.items():
        table = pq.read_table(sources[name.casefold()])
        source_columns = {column_name(c): c for c in table.column_names}
        absent = [c for c, _ in columns if c.casefold() not in source_columns]
        if absent:
            raise SystemExit(f"{name}: missing columns {absent}; original exports were not modified.")
        arrays = []
        for col, kind in columns:
            try:
                arrays.append(pc.cast(table[source_columns[col.casefold()]], TYPES[kind], safe=True))
            except (pa.ArrowException, ValueError) as exc:
                raise SystemExit(f"{name}.{col}: cannot safely convert to {kind}: {exc}") from exc
        cleaned = pa.table(arrays, names=[c for c, _ in columns])
        outfile = root / subfolder / (name + (".csv" if name == "dq_results" else ".parquet"))
        if outfile.exists():
            raise SystemExit(f"Existing source will not be overwritten: {outfile}")
        ready.append((name, cleaned, outfile))
    # Validate DQ text before writing any data, because the original query uses Windows-1252.
    for name, table, outfile in ready:
        if name == "dq_results":
            for row in table.to_pylist():
                for val in row.values():
                    if isinstance(val, str):
                        try:
                            val.encode("cp1252")
                        except UnicodeEncodeError as exc:
                            raise SystemExit("DQ contains text outside Windows-1252; preserve the export and update the DQ Power Query encoding to UTF-8 before converting.") from exc
                        if "\n" in val or "\r" in val:
                            raise SystemExit("DQ contains multiline fields; original CSV parser uses QuoteStyle.None. Preserve the export and update that parser before conversion.")
    for name, table, outfile in ready:
        outfile.parent.mkdir(parents=True, exist_ok=True)
        if name == "dq_results":
            with outfile.open("x", encoding="cp1252", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=table.column_names)
                writer.writeheader()
                writer.writerows(table.to_pylist())
        else:
            pq.write_table(table, outfile, version="1.0", compression="snappy")
        print(f"{name}: {table.num_rows:,} rows -> {outfile.relative_to(root)}")
    print(f"Recovered {len(ready)} source files. Set Power BI ProjectRoot to:\n{root}")

if __name__ == "__main__":
    main()
