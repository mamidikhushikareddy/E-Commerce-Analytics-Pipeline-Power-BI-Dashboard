"""Stdlib tests, also collected by pytest."""
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from src.bi.report_audit import AuditError, audit_report, markdown_report


def visual(name, kind, field_type="Measure", entity="Metrics", prop="Revenue",
           ref=None, x=0, y=0, width=100, height=100):
    return {"name": name, "position": {"x": x, "y": y, "width": width, "height": height},
            "visual": {"visualType": kind, "query": {"queryState": {
                "Data": {"projections": [{"queryRef": ref or f"{entity}.{prop}",
                    "field": {field_type: {"Expression": {"SourceRef": {"Entity": entity}},
                                           "Property": prop}}}]}}}}}


class ReportAuditTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.report = self.root / "fixture.pbix"

    def tearDown(self):
        self.tmp.cleanup()

    def make_fixture(self, visuals, *, include_page=True, binding=None):
        with zipfile.ZipFile(self.report, "w") as archive:
            base = "Report/definition/pages/"
            archive.writestr(base + "pages.json", json.dumps({"pageOrder": ["p"]}))
            if include_page:
                archive.writestr(base + "p/page.json", json.dumps(
                    {"name": "p", "displayName": "Page", "width": 400, "height": 200,
                     "pageBinding": binding or {}}))
            for v in visuals:
                archive.writestr(base + f"p/visuals/{v['name']}/visual.json", json.dumps(v))
            archive.writestr("DiagramLayout", json.dumps({"diagrams": [
                {"nodes": [{"nodeIndex": "Metrics"}]}]}).encode("utf-16-le"))
            archive.writestr("DataModel", b"opaque model data must not be parsed")

    def test_clean_inventory(self):
        self.make_fixture([visual("a", "cardVisual")])
        result = audit_report(self.report)
        self.assertEqual(result["page_count"], 1)
        self.assertEqual(result["visual_count"], 1)
        self.assertEqual(result["pages"][0]["cards"], 1)
        self.assertEqual(result["diagram_entities"], ["Metrics"])
        self.assertEqual(result["referenced_measures"], [["Metrics", "Revenue"]])
        self.assertEqual(result["findings"], [])
        self.assertIn("Page inventory", markdown_report(result))

    def test_findings(self):
        self.make_fixture([visual("a", "cardVisual"), visual("b", "cardVisual", x=10),
            visual("c", "tableEx", "Column", "Market", "customer_zip_code_prefix",
                   "Sum(Market.customer_zip_code_prefix)", x=350, y=100)])
        result = audit_report(self.report, density_limit=2)
        codes = {f["code"] for f in result["findings"]}
        self.assertTrue({"IDENTIFIER_AGGREGATION_REF", "DUPLICATE_CARD_BINDING",
                         "CANVAS_OVERFLOW", "VISUAL_OVERLAP", "VISUAL_DENSITY"} <= codes)

    def test_measure_bound_drillthrough(self):
        self.make_fixture([], binding={"type": "Drillthrough", "parameters": [
            {"fieldExpr": {"Measure": {"Expression": {"SourceRef": {"Entity": "Metrics"}},
                                      "Property": "Revenue"}}}]})
        self.assertIn("MEASURE_DRILLTHROUGH", [f["code"] for f in audit_report(self.report)["findings"]])

    def test_missing_page_fails(self):
        self.make_fixture([], include_page=False)
        with self.assertRaises(AuditError):
            audit_report(self.report)

    def test_unsupported_legacy_fails(self):
        with zipfile.ZipFile(self.report, "w") as archive:
            archive.writestr("Report/Layout", "{}")
        with self.assertRaises(AuditError):
            audit_report(self.report)

    def test_pbir_folder(self):
        folder = self.root / "Test.Report" / "definition" / "pages" / "p"
        folder.mkdir(parents=True)
        (folder.parent / "pages.json").write_text('{"pageOrder":["p"]}', encoding="utf-8")
        (folder / "page.json").write_text('{"displayName":"PBIR"}', encoding="utf-8")
        self.assertEqual(audit_report(folder.parents[2])["pages"][0]["name"], "PBIR")

    def test_invalid_density(self):
        self.make_fixture([])
        with self.assertRaises(AuditError):
            audit_report(self.report, density_limit=0)


if __name__ == "__main__":
    unittest.main()
