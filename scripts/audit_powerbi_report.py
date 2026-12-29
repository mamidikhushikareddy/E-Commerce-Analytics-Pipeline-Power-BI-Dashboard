"""Generate JSON and Markdown static BI audit artifacts: no model mutation."""
from argparse import ArgumentParser
import json
from pathlib import Path
import sys

from src.bi.report_audit import AuditError, audit_report, markdown_report


def main(argv=None):
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, default=Path("powerbi/Product_Pulse_AI.pbix"))
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/bi_audit"))
    parser.add_argument("--density-limit", type=int, default=15)
    parser.add_argument("--fail-on-high", action="store_true",
                        help="Return exit 2 on high-severity static review candidates")
    args = parser.parse_args(argv)
    try:
        report = audit_report(args.report, density_limit=args.density_limit)
        args.output_dir.mkdir(parents=True, exist_ok=True)
        (args.output_dir / "report_audit.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (args.output_dir / "report_audit.md").write_text(markdown_report(report), encoding="utf-8")
    except (AuditError, OSError) as exc:
        print(f"BI audit failed: {exc}", file=sys.stderr)
        return 1
    print(f"Audited {report['page_count']} pages, {report['visual_count']} visuals; "
          f"{len(report['findings'])} review candidates. Output: {args.output_dir}")
    return 2 if args.fail_on_high and any(f["severity"] == "high" for f in report["findings"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
