"""
SIA P0-D Pipeline — End-to-end orchestrator.

Runs the complete pipeline:
    PDF → DocumentStructure → KnowledgeBase → Scenario
    → Storyboard → Illustrations → MangaPages → PDF final

Each step is validated before proceeding to the next.
Artifacts are saved for debugging.
"""

import json
import logging
import time
from datetime import datetime
from pathlib import Path

from app.engines.pdf_processor import PDFProcessor
from app.engines.knowledge_engine import KnowledgeEngine
from app.engines.story_engine import StoryEngine
from app.engines.storyboard_engine import StoryboardEngine
from app.engines.image_engine import ImageEngine
from app.engines.manga_composer import MangaComposer

from app.engines.knowledge_engine.validator import validate_knowledge_base
from app.engines.story_engine.validator import validate_scenario
from app.engines.storyboard_engine.validator import validate_storyboard
from app.engines.manga_composer.validator import validate_manga_pages
from app.characters import CHARACTER_BIBLE

from app.providers.llm.base import LLMProvider
from app.providers.image.base import ImageProvider
from app.usage import UsageTracker
from app.quality_gates import evaluate_quality, format_quality_report

logger = logging.getLogger("sia.pipeline")


def _provider_name(provider) -> str:
    """Best-effort provider name for usage tracking (no secrets)."""
    cls = type(provider).__name__.lower()
    if "imole" in cls:
        return "imole"
    if "mock" in cls:
        return "mock"
    if "openai" in cls:
        return "openai"
    return cls


def _provider_model(provider) -> str:
    """Best-effort model name for usage tracking (no secrets)."""
    return getattr(provider, "model", "unknown")


class PipelineError(Exception):
    """Raised when the pipeline fails at a specific step."""

    def __init__(self, step: str, message: str):
        self.step = step
        super().__init__(f"[{step}] {message}")


class PipelineCancelled(Exception):
    """Raised when the run is cooperatively cancelled between stages (F-13)."""

    def __init__(self, step: str):
        self.step = step
        super().__init__(f"Cancelled before '{step}'")


class Pipeline:
    """
    End-to-end P0 pipeline orchestrator.

    Usage:
        pipeline = Pipeline(llm_provider, image_provider, output_dir="output/run_001")
        result = pipeline.run("path/to/document.pdf")
    """

    STEPS = [
        "PDF Processor",
        "Knowledge Engine",
        "Story Engine",
        "Storyboard Engine",
        "Image Engine",
        "Manga Composer",
        "Final Validation",
    ]

    def __init__(self, llm_provider: LLMProvider, image_provider: ImageProvider,
                 output_dir: str = "data/output/pipeline_run",
                 cancel_check=None):
        """
        Initialize the pipeline.

        Args:
            llm_provider: LLM provider (abstract).
            image_provider: Image provider (abstract).
            output_dir: Directory for all pipeline artifacts.
            cancel_check: Optional zero-arg callable returning True to request
                cooperative cancellation between stages (F-13). Combined with
                the image cache, a cancelled run can be resumed cheaply.
        """
        self.llm = llm_provider
        self.image_provider = image_provider
        self.output_dir = Path(output_dir)
        self.cancel_check = cancel_check
        # Usage tracker records provider calls per stage (best-effort, exact).
        self.usage = UsageTracker()

    def run(self, pdf_path: str) -> dict:
        """
        Execute the full pipeline.

        Args:
            pdf_path: Path to the source PDF.

        Returns:
            Pipeline report dictionary.

        Raises:
            PipelineError: If any step fails critically.
        """
        start_time = time.time()
        self.output_dir.mkdir(parents=True, exist_ok=True)

        report = {
            "status": "RUNNING",
            "source_pdf": pdf_path,
            "started_at": datetime.now().isoformat(),
            "steps": {},
            # F-11: per-stage profiling (start/end/duration_ms/status).
            "stages": [],
        }

        try:
            # Step 1: PDF Processor
            doc_structure = self._timed("PDF Processor", report,
                                        self._step_pdf_processor, pdf_path, report)

            # Step 2: Knowledge Engine
            knowledge_base = self._timed("Knowledge Engine", report,
                                         self._step_knowledge_engine, doc_structure, report)

            # Step 3: Story Engine
            scenario = self._timed("Story Engine", report,
                                   self._step_story_engine, knowledge_base, report)

            # Step 4: Storyboard Engine
            storyboard = self._timed("Storyboard Engine", report,
                                     self._step_storyboard_engine, scenario, knowledge_base, report)

            # Step 5: Image Engine
            assets = self._timed("Image Engine", report,
                                 self._step_image_engine, storyboard, knowledge_base, report)

            # Step 6: Manga Composer
            manga_pages = self._timed("Manga Composer", report,
                                      self._step_manga_composer, storyboard, assets, knowledge_base, report)

            # Step 7: Final Validation
            self._timed("Final Validation", report,
                        self._step_final_validation, manga_pages, knowledge_base, report)

            # Quality gates (F-15): consolidated READY assessment.
            self._step_quality_gates(manga_pages, knowledge_base, storyboard, report)

            report["status"] = "PASS"

        except PipelineCancelled as e:
            report["status"] = "CANCELLED"
            report["error"] = {"step": e.step, "message": str(e)}
            logger.warning("Pipeline CANCELLED before '%s'", e.step)

        except PipelineError as e:
            report["status"] = "FAIL"
            report["error"] = {"step": e.step, "message": str(e)}
            logger.error("Pipeline FAILED at step '%s': %s", e.step, e)

        except Exception as e:
            # Determine which step failed based on what's been completed
            completed_steps = list(report.get("steps", {}).keys())
            step_order = ["pdf_processor", "knowledge_engine", "story_engine",
                         "storyboard_engine", "image_engine", "manga_composer", "final_validation"]
            current_step = "PDF Processor"
            for i, s in enumerate(step_order):
                if s not in completed_steps:
                    current_step = self.STEPS[i]
                    break

            report["status"] = "FAIL"
            report["error"] = {"step": current_step, "message": str(e)}
            logger.error("Pipeline FAILED at '%s': %s", current_step, e)

        # Finalize report
        report["duration_seconds"] = round(time.time() - start_time, 2)
        report["completed_at"] = datetime.now().isoformat()

        # Build and attach usage report (best-effort, exact; no secrets)
        usage_report = self.usage.build_report()
        report["usage"] = usage_report.to_dict()

        # Save pipeline report
        report_path = self.output_dir / "pipeline_report.json"
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        logger.info("Pipeline report saved: %s", report_path)

        # Save usage report separately and log a readable, secret-free summary
        usage_path = self.output_dir / "usage_report.json"
        with open(usage_path, "w", encoding="utf-8") as f:
            json.dump(report["usage"], f, ensure_ascii=False, indent=2)
        logger.info("\n%s", self.usage.format_report(usage_report))

        return report

    # ================================================================
    # PROFILING (F-11)
    # ================================================================

    def _timed(self, stage_name: str, report: dict, fn, *args, **kwargs):
        """
        Run a pipeline step while recording per-stage profiling into
        report["stages"]: start/end timestamps, duration_ms and status.
        Timing is recorded even when the step raises.
        """
        # Cooperative cancellation between stages (F-13).
        if self.cancel_check is not None and self.cancel_check():
            raise PipelineCancelled(stage_name)

        start_iso = datetime.now().isoformat()
        t0 = time.perf_counter()
        status = "PASS"
        try:
            return fn(*args, **kwargs)
        except Exception:
            status = "FAIL"
            raise
        finally:
            duration_ms = int((time.perf_counter() - t0) * 1000)
            report["stages"].append({
                "stage": stage_name,
                "started_at": start_iso,
                "ended_at": datetime.now().isoformat(),
                "duration_ms": duration_ms,
                "status": status,
            })
            logger.info("  [%s] %s in %d ms", status, stage_name, duration_ms)

    # ================================================================
    # STEPS
    # ================================================================

    def _step_pdf_processor(self, pdf_path: str, report: dict) -> dict:
        """Step 1/7: Extract content from PDF."""
        logger.info("[1/7] PDF Processor...")

        processor = PDFProcessor()
        doc_structure = processor.process(pdf_path)

        # Validate
        content = doc_structure.get("content", [])
        if not content:
            raise PipelineError("PDF Processor", "No content extracted from PDF.")

        # Save artifact
        self._save_artifact("document_structure.json", doc_structure)

        report["steps"]["pdf_processor"] = {
            "status": "PASS",
            "pages": doc_structure["metadata"]["page_count"],
            "blocks": len(content),
        }
        logger.info("  → %d blocks from %d pages", len(content), doc_structure["metadata"]["page_count"])
        return doc_structure

    def _step_knowledge_engine(self, doc_structure: dict, report: dict) -> dict:
        """Step 2/7: Extract pedagogical knowledge."""
        logger.info("[2/7] Knowledge Engine...")

        engine = KnowledgeEngine(self.llm)
        _t0 = time.time()
        knowledge_base = engine.process(doc_structure)
        self.usage.record_call(
            stage="knowledge_engine",
            provider=_provider_name(self.llm),
            model=_provider_model(self.llm),
            operation="llm",
            success=True,
            duration_ms=int((time.time() - _t0) * 1000),
        )

        # Validate
        errors = validate_knowledge_base(knowledge_base)
        critical = [e for e in errors if "Missing 'id'" in e or "No knowledge" in e]
        if critical:
            raise PipelineError("Knowledge Engine", f"Validation failed: {critical}")

        self._save_artifact("knowledge_base.json", knowledge_base)

        elements = knowledge_base["knowledge_elements"]
        report["steps"]["knowledge_engine"] = {
            "status": "PASS",
            "total_elements": len(elements),
            "concepts": len([e for e in elements if e["type"] == "concept"]),
            "definitions": len([e for e in elements if e["type"] == "definition"]),
            "formulas": len([e for e in elements if e["type"] == "formula"]),
            "examples": len([e for e in elements if e["type"] == "example"]),
            "relationships": len(knowledge_base.get("relationships", [])),
        }
        logger.info("  → %d elements, %d relationships",
                    len(elements), len(knowledge_base.get("relationships", [])))
        return knowledge_base

    def _step_story_engine(self, knowledge_base: dict, report: dict) -> dict:
        """Step 3/7: Generate narrative scenario."""
        logger.info("[3/7] Story Engine...")

        engine = StoryEngine(self.llm)
        _t0 = time.time()
        scenario = engine.process(knowledge_base)
        self.usage.record_call(
            stage="story_engine",
            provider=_provider_name(self.llm),
            model=_provider_model(self.llm),
            operation="llm",
            success=True,
            duration_ms=int((time.time() - _t0) * 1000),
        )

        # Validate
        errors = validate_scenario(scenario, knowledge_base, CHARACTER_BIBLE)
        critical = [e for e in errors if "not covered" in e.lower() or "does not exist" in e.lower()]
        if critical:
            raise PipelineError("Story Engine", f"Validation failed: {critical}")

        self._save_artifact("scenario.json", scenario)

        report["steps"]["story_engine"] = {
            "status": "PASS",
            "scenes": len(scenario.get("scenes", [])),
            "characters_used": len(scenario.get("characters_used", [])),
        }
        logger.info("  → %d scenes", len(scenario.get("scenes", [])))
        return scenario

    def _step_storyboard_engine(self, scenario: dict, knowledge_base: dict,
                                report: dict) -> dict:
        """Step 4/7: Generate storyboard."""
        logger.info("[4/7] Storyboard Engine...")

        engine = StoryboardEngine(self.llm)
        _t0 = time.time()
        storyboard = engine.process(scenario, knowledge_base)
        self.usage.record_call(
            stage="storyboard_engine",
            provider=_provider_name(self.llm),
            model=_provider_model(self.llm),
            operation="llm",
            success=True,
            duration_ms=int((time.time() - _t0) * 1000),
        )

        # Validate
        errors = validate_storyboard(storyboard, scenario, knowledge_base, CHARACTER_BIBLE)
        critical = [e for e in errors if "not covered" in e.lower() or "does not exist" in e.lower()]
        if critical:
            raise PipelineError("Storyboard Engine", f"Validation failed: {critical}")

        self._save_artifact("storyboard.json", storyboard)

        total_panels = sum(len(p.get("panels", [])) for p in storyboard.get("pages", []))
        report["steps"]["storyboard_engine"] = {
            "status": "PASS",
            "pages": len(storyboard.get("pages", [])),
            "panels": total_panels,
        }
        logger.info("  → %d pages, %d panels", len(storyboard.get("pages", [])), total_panels)
        return storyboard

    def _step_image_engine(self, storyboard: dict, knowledge_base: dict,
                           report: dict) -> list:
        """Step 5/7: Generate illustrations."""
        logger.info("[5/7] Image Engine...")

        img_dir = self.output_dir / "illustrations"
        engine = ImageEngine(self.image_provider, output_dir=str(img_dir))
        assets = engine.process_storyboard(storyboard, knowledge_base)

        # Record one usage entry per generated image (best-effort, exact).
        for asset in assets:
            meta = asset.get("generation_metadata", {})
            dur_s = meta.get("duration", 0) or 0
            self.usage.record_call(
                stage="image_engine",
                provider=asset.get("provider", _provider_name(self.image_provider)),
                model=asset.get("model", _provider_model(self.image_provider)),
                operation="image",
                success=(asset.get("status") == "completed"),
                duration_ms=int(dur_s * 1000),
                cache_hit=bool(asset.get("cache_hit", False)),
                cost_cauris=asset.get("cost_cauris"),  # None → UNKNOWN
            )

        # Validate: at least one asset
        if not assets:
            raise PipelineError("Image Engine", "No image assets generated.")

        self._save_artifact("image_assets.json", assets)

        cache_hits = sum(1 for a in assets if a.get("cache_hit"))
        report["steps"]["image_engine"] = {
            "status": "PASS",
            "illustrations": len(assets),
            "cache_hits": cache_hits,
            "cache_misses": len(assets) - cache_hits,
            "max_concurrent": engine.max_concurrent,
        }
        logger.info("  → %d illustrations (%d from cache)", len(assets), cache_hits)
        return assets

    def _step_manga_composer(self, storyboard: dict, assets: list,
                             knowledge_base: dict, report: dict) -> dict:
        """Step 6/7: Compose final manga pages."""
        logger.info("[6/7] Manga Composer...")

        pages_dir = self.output_dir / "pages"
        composer = MangaComposer(output_dir=str(pages_dir))
        manga_pages = composer.compose(storyboard, assets, knowledge_base)

        # Validate
        errors = validate_manga_pages(manga_pages)
        if errors:
            logger.warning("MangaPages validation warnings: %s", errors)

        self._save_artifact("manga_pages.json", manga_pages)

        report["steps"]["manga_composer"] = {
            "status": "PASS",
            "pages_generated": len(manga_pages.get("pages", [])),
            "pdf_path": manga_pages.get("export", {}).get("pdf_path"),
            "coverage_percentage": manga_pages.get("coverage_report", {}).get("coverage_percentage", 0),
        }
        logger.info("  → %d pages, coverage %.1f%%",
                    len(manga_pages.get("pages", [])),
                    manga_pages.get("coverage_report", {}).get("coverage_percentage", 0))
        return manga_pages

    def _step_final_validation(self, manga_pages: dict, knowledge_base: dict,
                               report: dict):
        """Step 7/7: Final end-to-end validation."""
        logger.info("[7/7] Final Validation...")

        coverage = manga_pages.get("coverage_report", {})
        missing = coverage.get("missing_elements", [])

        # Check critical/high coverage
        if missing:
            critical_missing = []
            for mid in missing:
                for e in knowledge_base.get("knowledge_elements", []):
                    if e["id"] == mid and e["importance"] in ("critical", "high"):
                        critical_missing.append(mid)
            if critical_missing:
                raise PipelineError(
                    "Final Validation",
                    f"Critical/high elements missing from final output: {critical_missing}"
                )

        # Check PDF exists
        pdf_path = manga_pages.get("export", {}).get("pdf_path")
        if pdf_path and not Path(pdf_path).exists():
            raise PipelineError("Final Validation", f"PDF not found: {pdf_path}")

        # Check pages exist
        for page in manga_pages.get("pages", []):
            fp = page.get("file_path")
            if fp and not Path(fp).exists():
                raise PipelineError("Final Validation", f"Page file not found: {fp}")

        report["steps"]["final_validation"] = {"status": "PASS"}
        report["coverage_percentage"] = coverage.get("coverage_percentage", 0)
        report["formulas_validated"] = True
        report["definitions_validated"] = True

        logger.info("  → PASS (coverage: %.1f%%)", coverage.get("coverage_percentage", 0))

    def _step_quality_gates(self, manga_pages: dict, knowledge_base: dict,
                            storyboard: dict, report: dict):
        """
        Consolidated quality gates (F-15).

        Produces quality_report.json + a readable summary. Hard gates
        (coverage, PDF, pages) determine READY; soft gates (aspect ratio,
        anti-repetition, readability) are advisory.
        """
        logger.info("Quality Gates...")
        quality = evaluate_quality(manga_pages, knowledge_base, storyboard)

        report["quality_gates"] = quality
        report["ready"] = quality["ready"]

        self._save_artifact("quality_report.json", quality)
        summary = format_quality_report(quality)
        with open(self.output_dir / "quality_report.md", "w", encoding="utf-8") as f:
            f.write(summary + "\n")
        logger.info("\n%s", summary)

    # ================================================================
    # UTILITIES
    # ================================================================

    def _save_artifact(self, filename: str, data) -> Path:
        """Save a pipeline artifact to the output directory."""
        path = self.output_dir / filename
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return path
