"""Read-only PBIR metadata audit for PBIX files and enhanced PBIR report folders.

No Analysis Services connection or data extraction. Static findings are review
candidates, not measured performance or evidence of data/security correctness.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from typing import Any
import json
import math
import re
import zipfile

MAX_METADATA_BYTES = 8 * 1024 * 1024
CARD_TYPES = {"card", "cardVisual", "multiRowCard", "kpi"}
SLICER_TYPES = {"slicer", "listSlicer", "textSlicer"}
DECORATIVE_TYPES = {"shape", "textbox", "image", "actionButton", "pageNavigator", "bookmarkNavigator"}
IDENTIFIER = re.compile(r"(?:^|_)(?:id|key|zip|postal|year)(?:_|$)|(?:^|_)code(?:_|$)", re.I)
AGGREGATION = re.compile(r"^(Sum|Average|Min|Max)\((.+)\)$", re.I)


class AuditError(ValueError):
    """A report cannot be safely inspected."""


def _load_json(raw: bytes, name: str) -> dict:
    if len(raw) > MAX_METADATA_BYTES:
        raise AuditError(f"Metadata too large: {name}")
    try:
        # DiagramLayout is commonly UTF-16LE without a BOM; PBIR is UTF-8.
        encoding = "utf-16-le" if raw.startswith(b"{\x00") else (
            "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
        )
        obj = json.loads(raw.decode(encoding))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise AuditError(f"Invalid report metadata: {name}") from exc
    if not isinstance(obj, dict):
        raise AuditError(f"Expected JSON object: {name}")
    return obj


def _file_hash(path: Path) -> str:
    digest = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _metadata(path: Path) -> tuple[dict[str, dict], str | None, int | None]:
    files: dict[str, dict] = {}
    if path.is_file():
        artifact_hash, size = _file_hash(path), path.stat().st_size
        try:
            with zipfile.ZipFile(path) as package:
                for member in package.infolist():
                    name = member.filename
                    if name == "DiagramLayout" or (
                        name.startswith("Report/definition/") and name.endswith(".json")
                    ):
                        if member.file_size > MAX_METADATA_BYTES:
                            raise AuditError(f"Metadata too large: {name}")
                        if name in files:
                            raise AuditError(f"Duplicate package metadata path: {name}")
                        files[name] = _load_json(package.read(member), name)
        except zipfile.BadZipFile as exc:
            raise AuditError("Not a readable PBIX/ZIP package") from exc
        return files, artifact_hash, size
    if path.is_dir():
        definition = path / "definition" if (path / "definition").is_dir() else path
        if not (definition / "pages" / "pages.json").is_file():
            raise AuditError("Expected a .Report folder or its enhanced PBIR definition directory")
        for item in sorted(definition.rglob("*.json")):
            # Do not follow symlinks to files outside a supplied report folder.
            if item.is_symlink() or not item.resolve().is_relative_to(definition.resolve()):
                continue
            if item.stat().st_size > MAX_METADATA_BYTES:
                raise AuditError(f"Metadata too large: {item.name}")
            name = "Report/definition/" + item.relative_to(definition).as_posix()
            files[name] = _load_json(item.read_bytes(), name)
        return files, None, None
    raise AuditError(f"Report not found: {path.name}")


def _field_nodes(value: Any):
    """Yield explicit entity/property references from a projection expression."""
    if isinstance(value, dict):
        for kind in ("Column", "Measure"):
            expr = value.get(kind)
            if isinstance(expr, dict):
                entity = expr.get("Expression", {}).get("SourceRef", {}).get("Entity")
                prop = expr.get("Property")
                if isinstance(entity, str) and isinstance(prop, str):
                    yield kind, entity, prop
        for child in value.values():
            yield from _field_nodes(child)
    elif isinstance(value, list):
        for child in value:
            yield from _field_nodes(child)


def _projections(visual: dict) -> list[dict]:
    result = []
    for role, state in visual.get("query", {}).get("queryState", {}).items():
        for p in state.get("projections", []):
            fields = list(dict.fromkeys(_field_nodes(p.get("field", {}))))
            result.append({"role": role, "query_ref": p.get("queryRef", ""),
                           "fields": [list(f) for f in fields]})
    return result


def _rect(visual: dict) -> tuple[float, float, float, float] | None:
    p = visual.get("position", {})
    values = tuple(p.get(k) for k in ("x", "y", "width", "height"))
    if not all(isinstance(v, (int, float)) and not isinstance(v, bool)
               and math.isfinite(v) for v in values):
        return None
    if values[2] <= 0 or values[3] <= 0:
        return None
    return values


def _overlap(a: tuple, b: tuple) -> float:
    x1, y1, w1, h1 = a
    x2, y2, w2, h2 = b
    width = max(0, min(x1 + w1, x2 + w2) - max(x1, x2))
    height = max(0, min(y1 + h1, y2 + h2) - max(y1, y2))
    return width * height / min(w1 * h1, w2 * h2)


def audit_report(path: str | Path, *, density_limit: int = 15) -> dict:
    """Return a deterministic, machine-readable static report inventory."""
    if density_limit < 1:
        raise AuditError("Density limit must be positive")
    path = Path(path)
    files, artifact_hash, size = _metadata(path)
    base = "Report/definition/pages/"
    order_doc = files.get(base + "pages.json")
    if not order_doc or not isinstance(order_doc.get("pageOrder"), list):
        raise AuditError("Enhanced PBIR pages metadata not found; export as PBIP/PBIR first")
    page_order = order_doc["pageOrder"]
    if not all(isinstance(p, str) for p in page_order) or len(page_order) != len(set(page_order)):
        raise AuditError("Invalid or duplicate entries in pageOrder")

    findings, pages = [], []
    entities, measure_refs, column_refs = set(), set(), set()
    visual_types = Counter()
    synced_groups = defaultdict(list)
    drillthrough_pages = []

    def add(code, severity, page, detail, visual_ids=()):
        findings.append({"code": code, "severity": severity, "page": page,
                         "detail": detail, "visual_ids": list(visual_ids)})

    for page_id in page_order:
        prefix = base + page_id + "/"
        page = files.get(prefix + "page.json")
        if not page:
            raise AuditError(f"Missing page definition: {page_id}")
        title = page.get("displayName", page_id)
        containers = [(name, v) for name, v in sorted(files.items())
                      if name.startswith(prefix + "visuals/") and name.endswith("/visual.json")]
        page_types = Counter()
        page_entities, page_measures = set(), set()
        card_refs = defaultdict(list)
        rects = []
        for name, container in containers:
            visual = container.get("visual", {})
            vid = container.get("name", name.split("/")[-2])
            kind = visual.get("visualType", "group_or_unknown")
            page_types[kind] += 1
            projections = _projections(visual)
            for projection in projections:
                ref = projection["query_ref"]
                for field_kind, entity, prop in projection["fields"]:
                    entities.add(entity)
                    page_entities.add(entity)
                    if field_kind == "Measure":
                        page_measures.add((entity, prop))
                        measure_refs.add((entity, prop))
                    else:
                        column_refs.add((entity, prop))
                        if AGGREGATION.match(ref) and IDENTIFIER.search(prop):
                            add("IDENTIFIER_AGGREGATION_REF", "high", title,
                                f"Identifier/date field {entity}.{prop} has query reference {ref}; inspect summarization in Desktop.",
                                [vid])
                        if AGGREGATION.match(ref) and (
                            prop.lower().endswith(("_pct", "_rate", "_ratio", "_share", "_percent"))
                            or prop.lower() in {"wape", "mae", "rmse", "bias"}
                        ):
                            add("NONADDITIVE_AGGREGATION_REF", "medium", title,
                                f"{ref} may aggregate a non-additive rate or evaluation metric; verify grain and denominator.",
                                [vid])
            if kind in CARD_TYPES:
                signature = tuple(sorted((f[1], f[2]) for p in projections
                                         for f in p["fields"] if f[0] == "Measure"))
                if signature:
                    card_refs[signature].append(vid)
            sync = visual.get("syncGroup", {}).get("groupName")
            if sync:
                synced_groups[sync].append({"page": title, "visual_id": vid,
                                            "fields": sorted({p["query_ref"] for p in projections})})
            box = _rect(container)
            # Skip nested/grouped visuals: coordinates may be relative to parents.
            if box and not container.get("parentGroupName"):
                x, y, w, h = box
                pw, ph = page.get("width"), page.get("height")
                if isinstance(pw, (int, float)) and isinstance(ph, (int, float)):
                    if x < -2 or y < -2 or x+w > pw+2 or y+h > ph+2:
                        add("CANVAS_OVERFLOW", "medium", title,
                            f"{kind} exceeds the {pw:g} × {ph:g} canvas (2 px tolerance).", [vid])
                if kind not in DECORATIVE_TYPES and kind != "group_or_unknown":
                    rects.append((vid, box))
        for (first, a), (second, b) in combinations(rects, 2):
            overlap = _overlap(a, b)
            if overlap >= .15:
                add("VISUAL_OVERLAP", "medium", title,
                    f"Bounding boxes overlap by {overlap:.0%} of the smaller visual; inspect intentional layering.",
                    [first, second])
        for signature, ids in sorted(card_refs.items()):
            if len(ids) > 1:
                refs = ", ".join(f"{e}.{m}" for e, m in signature)
                add("DUPLICATE_CARD_BINDING", "medium", title,
                    f"{len(ids)} cards use the same measure binding ({refs}); compare filters and remove redundant cards if equivalent.", ids)
        count = len(containers)
        if count > density_limit:
            add("VISUAL_DENSITY", "medium", title,
                f"{count} visual containers exceed the configurable {density_limit}-visual review threshold; benchmark before consolidation.")
        binding = page.get("pageBinding", {})
        if binding.get("type") == "Drillthrough":
            drillthrough_pages.append(title)
            for parameter in binding.get("parameters", []):
                for field_kind, entity, prop in _field_nodes(parameter.get("fieldExpr", {})):
                    if field_kind == "Measure":
                        add("MEASURE_DRILLTHROUGH", "high", title,
                            f"Drillthrough binds measure {entity}.{prop}; validate source context and prefer a stable entity key when appropriate.")
        pages.append({"page_id": page_id, "name": title, "visuals": count,
                      "cards": sum(page_types[t] for t in CARD_TYPES),
                      "slicers": sum(page_types[t] for t in SLICER_TYPES),
                      "visual_types": dict(sorted(page_types.items())),
                      "referenced_entities": sorted(page_entities),
                      "referenced_measures": [list(f) for f in sorted(page_measures)],
                      "drillthrough": binding.get("type") == "Drillthrough"})
        visual_types.update(page_types)
    for group, records in sorted(synced_groups.items()):
        fields = {f for record in records for f in record["fields"]}
        if len(fields) > 1:
            add("MIXED_SYNC_FIELDS", "medium", "Report",
                f"Sync group {group} uses multiple field references; verify compatibility.")
    diagram_nodes = sorted({
        n["nodeIndex"] for d in files.get("DiagramLayout", {}).get("diagrams", [])
        for n in d.get("nodes", []) if isinstance(n.get("nodeIndex"), str)
    })
    bookmarks = [n for n in files if "/bookmarks/" in n and n.endswith(".bookmark.json")]
    # Visual bindings are not proof that the model lacks unreferenced tables.
    return {
        "audit_version": 1, "report": path.name, "sha256": artifact_hash,
        "file_size_bytes": size, "density_limit": density_limit,
        "page_count": len(pages), "visual_count": sum(visual_types.values()),
        "visual_types": dict(sorted(visual_types.items())),
        "referenced_entities": sorted(entities),
        "referenced_measures": [list(f) for f in sorted(measure_refs)],
        "referenced_columns": [list(f) for f in sorted(column_refs)],
        "diagram_entities": diagram_nodes,
        "bookmark_definition_count": len(bookmarks),
        "drillthrough_pages": drillthrough_pages,
        "sync_groups": dict(sorted(synced_groups.items())),
        "pages": pages, "findings": findings,
        "limitations": [
            "Static metadata only: no DAX evaluation, relationship/cardinality validation, or security validation.",
            "Query reference strings can retain aggregate-looking names; confirm effective summarization in Power BI Desktop.",
            "Density, bounding-box overlap, and duplicate bindings are review heuristics, not runtime performance results.",
            "Diagram entities and visual references are not a complete semantic model inventory.",
            "Bookmark counts reflect accessible enhanced-PBIR definition files, not user-created personal bookmarks.",
        ],
    }


def markdown_report(report: dict) -> str:
    def fmt(value: Any) -> str:
        return str(value).replace("|", "\\|").replace("\n", " ")
    rows = [
        "# Static Power BI report audit", "",
        f"Report: `{report['report']}`",
        f"Pages: **{report['page_count']}** · visuals: **{report['visual_count']}** · cards: **{sum(p['cards'] for p in report['pages'])}**",
        f"Distinct measure references: **{len(report['referenced_measures'])}** · visual-referenced entities: **{len(report['referenced_entities'])}**",
        f"PBIX file size: {report['file_size_bytes'] / (1024 * 1024):.2f} MiB" if report["file_size_bytes"] is not None else "PBIR folder (no PBIX size).",
        "", "## Page inventory", "",
        "| Page | Visuals | Cards | Slicers | Drillthrough |", "|---|---:|---:|---:|---|",
    ]
    for p in report["pages"]:
        rows.append(f"| {fmt(p['name'])} | {p['visuals']} | {p['cards']} | {p['slicers']} | {'Yes' if p['drillthrough'] else 'No'} |")
    counts = Counter(f["severity"] for f in report["findings"])
    rows += ["", "## Findings to investigate", "",
             f"High: {counts['high']} · Medium: {counts['medium']}. Findings identify review candidates, not tested defects.",
             "", "| Severity | Page | Finding | Detail | Visual ID(s) |", "|---|---|---|---|---|"]
    for f in report["findings"]:
        rows.append("| " + " | ".join(map(fmt, [f["severity"], f["page"], f["code"], f["detail"], ", ".join(f["visual_ids"])])) + " |")
    rows += ["", "## Diagram entities", "", ", ".join(f"`{v}`" for v in report["diagram_entities"]) or "Not available.",
             "", "## Report bindings", "", ", ".join(f"`{v}`" for v in report["referenced_entities"]),
             "", f"Accessible bookmark definitions: {report['bookmark_definition_count']}.",
             "", "## Limitations", ""]
    rows += [f"- {x}" for x in report["limitations"]]
    return "\n".join(rows) + "\n"
