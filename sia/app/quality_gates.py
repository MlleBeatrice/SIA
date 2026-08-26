"""
Quality Gates (F-15).

Consolidated, explicit quality gates run after composition. The manga is
marked READY only when all hard gates pass. Produces a structured report
(quality_report.json) plus a readable summary.

Gates:
- coverage        : all critical/high knowledge elements present (HARD)
- pdf_valid       : the exported PDF exists and is non-empty (HARD)
- pages_exist     : every page image file exists (HARD)
- aspect_ratio    : pages are portrait, close to the mobile 2:3 target (SOFT)
- anti_repetition : no formula/definition rendered in full on every panel (SOFT)
- readability     : text elements estimated to fit their boxes (SOFT)

HARD gate failure → not READY. SOFT gate failure → advisory warning.
No secrets are ever included in the report.
"""

import logging
from pathlib import Path

from app.engines.manga_composer.readability import estimate_text_fits, MIN_FORMULA_SIZE

logger = logging.getLogger("sia.quality_gates")

# Mobile 2:3 target ratio (height / width).
TARGET_RATIO = 1.5
RATIO_TOLERANCE = 0.08


def _gate(name, passed, severity, detail=""):
    return {"gate": name, "passed": bool(passed), "severity": severity, "detail": detail}


def evaluate_quality(manga_pages: dict, knowledge_base: dict,
                     storyboard: dict = None) -> dict:
    """
    Evaluate all quality gates and return a consolidated report.

    Returns:
        {
          "ready": bool,          # all HARD gates passed
          "gates": [ {gate, passed, severity, detail}, ... ],
          "summary": {"hard_failed": int, "soft_failed": int},
        }
    """
    gates = []

    # ---- coverage (HARD) ----
    coverage = manga_pages.get("coverage_report", {})
    missing = coverage.get("missing_elements", [])
    critical_missing = [
        e["id"] for e in knowledge_base.get("knowledge_elements", [])
        if e["id"] in missing and e["importance"] in ("critical", "high")
    ]
    gates.append(_gate(
        "coverage", not critical_missing, "hard",
        f"missing critical/high: {critical_missing}" if critical_missing else "all covered",
    ))

    # ---- pdf_valid (HARD) ----
    pdf_path = manga_pages.get("export", {}).get("pdf_path")
    pdf_ok = bool(pdf_path) and Path(pdf_path).exists() and Path(pdf_path).stat().st_size > 0
    gates.append(_gate("pdf_valid", pdf_ok, "hard",
                       pdf_path or "no pdf path"))

    # ---- pages_exist (HARD) ----
    pages = manga_pages.get("pages", [])
    missing_pages = [p.get("page_number") for p in pages
                     if not (p.get("file_path") and Path(p["file_path"]).exists())]
    gates.append(_gate("pages_exist", not missing_pages and len(pages) > 0, "hard",
                       f"missing pages: {missing_pages}" if missing_pages else f"{len(pages)} pages"))

    # ---- aspect_ratio (SOFT) ----
    ratio_ok = True
    ratio_detail = "ok"
    for p in pages:
        dims = p.get("dimensions", {})
        w, h = dims.get("width", 0), dims.get("height", 0)
        if w <= 0 or h <= 0:
            ratio_ok = False
            ratio_detail = "invalid dimensions"
            break
        ratio = h / w
        if h <= w or abs(ratio - TARGET_RATIO) > RATIO_TOLERANCE:
            ratio_ok = False
            ratio_detail = f"page {p.get('page_number')} ratio {ratio:.2f} (target {TARGET_RATIO})"
            break
    gates.append(_gate("aspect_ratio", ratio_ok, "soft", ratio_detail))

    # ---- anti_repetition (SOFT) ----
    rep_detail = "ok"
    rep_ok = True
    if storyboard:
        # Count, per ke, how many panels render the FULL text.
        full_counts = {}
        occ_counts = {}
        for page in storyboard.get("pages", []):
            for panel in page.get("panels", []):
                for te in panel.get("text_elements", []):
                    kid = te.get("source_knowledge_id")
                    if not kid or te.get("type") not in ("formula", "definition"):
                        continue
                    occ_counts[kid] = occ_counts.get(kid, 0) + 1
                    if te.get("render_full"):
                        full_counts[kid] = full_counts.get(kid, 0) + 1
        # Flag any ke that appears 3+ times but renders full EVERY time.
        offenders = [kid for kid, occ in occ_counts.items()
                     if occ >= 3 and full_counts.get(kid, 0) == occ]
        if offenders:
            rep_ok = False
            rep_detail = f"always-full elements: {offenders}"
    gates.append(_gate("anti_repetition", rep_ok, "soft", rep_detail))

    # ---- readability (SOFT) ----
    read_ok = True
    read_detail = "ok"
    if storyboard:
        problems = []
        for page in storyboard.get("pages", []):
            for panel in page.get("panels", []):
                for te in panel.get("text_elements", []):
                    content = te.get("content", "")
                    if not content:
                        continue
                    # Conservative box estimate for a mobile panel.
                    if not estimate_text_fits(content, 300, 120, MIN_FORMULA_SIZE):
                        problems.append(panel.get("id", "?"))
                        break
        if problems:
            read_ok = False
            read_detail = f"possible overflow in panels: {problems[:5]}"
    gates.append(_gate("readability", read_ok, "soft", read_detail))

    hard_failed = [g for g in gates if g["severity"] == "hard" and not g["passed"]]
    soft_failed = [g for g in gates if g["severity"] == "soft" and not g["passed"]]

    return {
        "ready": len(hard_failed) == 0,
        "gates": gates,
        "summary": {"hard_failed": len(hard_failed), "soft_failed": len(soft_failed)},
    }


def format_quality_report(report: dict) -> str:
    """Render a readable, secret-free summary of the quality report."""
    lines = ["Quality Gates", "=" * 40]
    status = "READY" if report["ready"] else "NOT READY"
    lines.append(f"Status: {status}")
    for g in report["gates"]:
        mark = "PASS" if g["passed"] else "FAIL"
        lines.append(f"  [{mark}] {g['gate']} ({g['severity']}) — {g['detail']}")
    s = report["summary"]
    lines.append(f"Hard failed: {s['hard_failed']}  Soft failed: {s['soft_failed']}")
    return "\n".join(lines)
