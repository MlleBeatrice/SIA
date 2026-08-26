# SIA — P0 Quality Audit (Phase 0)

**Date:** 2026-08-25
**Scope:** Full audit of the P0 pipeline before quality hardening.
**Rule:** No code was modified during this audit.

## Baseline

- **228 tests collected**, previously 205 passed / 5 skipped / 0 failed (P0-D added ~18 tests).
- Pipeline runs end-to-end with the real Imọlẹ provider.
- Real run measured: **~744 seconds (~12.4 min)** for the 4-page physics fixture → 9 knowledge elements, 7 scenes, 14 panels, 14 images, 7 pages, PDF.

## Architecture Map (verified)

```
PDFProcessor.process(pdf)          → DocumentStructure   (app/engines/pdf_processor/processor.py)
KnowledgeEngine.process(ds)        → KnowledgeBase       (app/engines/knowledge_engine/engine.py)
StoryEngine.process(kb)            → Scenario            (app/engines/story_engine/engine.py)
StoryboardEngine.process(sc, kb)   → Storyboard          (app/engines/storyboard_engine/engine.py)
ImageEngine.process_storyboard()   → [ImageAsset]        (app/engines/image_engine/engine.py)
MangaComposer.compose(sb, a, kb)   → MangaPages          (app/engines/manga_composer/engine.py)
Pipeline.run(pdf)                  → report + artifacts  (app/pipeline.py)
UI                                 → app_ui.py (Streamlit)
```

Providers are correctly abstracted (`LLMProvider`, `ImageProvider`). No engine imports a concrete provider. API key is read only via `app/config` from environment.

---

## Findings

### F-01 — Sequential image generation (PERFORMANCE, HIGH)
- **File/Function:** `app/engines/image_engine/engine.py` → `process_storyboard()`
- **Cause:** Panels are generated in a plain `for` loop; each call blocks on Imọlẹ async job polling.
- **Impact:** 14 images × ~30-45s = the dominant cost (~10-12 min of the ~12.4 min total).
- **Solution:** Controlled concurrency with a thread pool, `MAX_CONCURRENT_IMAGE_REQUESTS` (default 3-4). I/O-bound → threads are appropriate.
- **Risk:** Race conditions on shared state, provider rate limits. Mitigate with per-panel isolation and bounded pool.
- **Tests:** concurrency correctness, ordering preserved, no asset corruption, partial-failure handling.

### F-02 — No image cache (PERFORMANCE, HIGH)
- **File/Function:** `image_engine/engine.py` — a `fingerprint` is computed but never used to skip generation.
- **Cause:** No cache lookup/store. Re-runs regenerate everything.
- **Impact:** Re-generation and resume are expensive; wasted cauris.
- **Solution:** Local file cache keyed by fingerprint (provider+model+prompt+negative+style+dimensions). Cache hit → reuse saved PNG.
- **Risk:** Stale cache if inputs change (mitigated by including all inputs in the hash), corrupt cache files (validate on read).
- **Tests:** hit, miss, prompt change, model change, corruption, invalidation.

### F-03 — Fingerprint incomplete (CACHE CORRECTNESS, MEDIUM)
- **File/Function:** `image_engine/prompt_builder.py` → `compute_prompt_fingerprint()`
- **Cause:** Fingerprint omits `negative_prompt`, provider, model, and dimensions.
- **Impact:** Cache collisions across models/dimensions.
- **Solution:** Include provider, model, negative_prompt, width, height, style.
- **Risk:** Low.
- **Tests:** fingerprint changes when any input changes.

### F-04 — Image deformation on composition (VISUAL, HIGH)
- **File/Function:** `manga_composer/engine.py` → `_compose_page()` uses `ill.resize((pos["w"], pos["h"]))`.
- **Cause:** Forced resize to panel box destroys the original aspect ratio.
- **Impact:** Characters look stretched/squashed — a top user complaint.
- **Solution:** `cover + center-crop` (or `contain`) preserving ratio. Add a non-deformation test.
- **Risk:** Minor cropping of image edges (acceptable, controlled).
- **Tests:** aspect-ratio preservation, no stretch.

### F-05 — Page format not mobile-first (VISUAL, MEDIUM)
- **File/Function:** `app/contracts/manga_pages.py` → 1240×1754 (A4, ~1:1.41).
- **Cause:** Print-oriented ratio, not mobile 2:3.
- **Impact:** Poor mobile reading.
- **Solution:** Introduce configurable mobile-first portrait (~2:3, e.g. 1080×1620). Keep configurable.
- **Risk:** Layout recalculation. Covered by layout work.
- **Tests:** page dimensions, ratio.

### F-06 — Rigid grid layout only (VISUAL, MEDIUM)
- **File/Function:** `manga_composer/engine.py` → `_calculate_panel_positions()` only does uniform grid.
- **Cause:** No layout variety; ignores `layout.type` beyond columns/rows.
- **Impact:** Monotonous pages, no visual hierarchy.
- **Solution:** Layout templates (GRID, FULL_WIDTH, HERO, TWO_HORIZONTAL, TWO_VERTICAL, THREE_PANEL, SPLASH). Storyboard picks per narrative intent.
- **Risk:** Composition regressions; keep GRID as safe default.
- **Tests:** each layout produces valid non-overlapping positions within page bounds.

### F-07 — Narrative is definition-restitution, not story (NARRATIVE, HIGH)
- **File/Function:** `story_engine/prompts.py` → SYSTEM_PROMPT.
- **Cause:** Prompt asks to "transform knowledge into a story" but pushes dialogue/definition_display forms directly; no pedagogical arc (problem → exploration → discovery → synthesis).
- **Impact:** Flat "Professor says X, Student repeats X" output.
- **Solution:** Rework prompt to enforce: pedagogical intent → narrative arc → scenes where the learner deduces knowledge through action; formal definition/formula appears as SYNTHESIS. Keep exactitude rules intact.
- **Risk:** LLM might under-cover critical elements — existing coverage validator still enforces presence.
- **Tests:** coverage still passes; presence of arc fields; formula/definition preservation unchanged.

### F-08 — No anti-repetition strategy (NARRATIVE, MEDIUM)
- **File/Function:** `story_engine/*` + `storyboard_engine/engine.py` `_attach_text_elements()`.
- **Cause:** `_attach_text_elements` re-injects the FULL definition/formula into EVERY panel that references the ke — guaranteeing verbatim repetition across panels.
- **Impact:** Same definition printed on multiple pages; feels redundant.
- **Solution:** Assign each ke a narrative role (`first_exposure`, `reinforcement`, `final_recap`); only render full definition on first_exposure/recap. Add redundancy validator.
- **Risk:** Under-exposure of a critical element — guard by ensuring at least one full exposure.
- **Tests:** redundancy detection, intentional-recap allowance.

### F-09 — Character consistency weak (VISUAL, HIGH)
- **File/Function:** `characters/bible.py` + `storyboard_engine/engine.py` `_build_image_prompt()` + `image_engine/prompt_builder.py`.
- **Cause:** Two different prompt builders exist (storyboard's `_build_image_prompt` and image_engine's `build_image_prompt`), each assembling character descriptions differently. No single canonical "character DNA" string. No seed stability per character.
- **Impact:** Characters drift visually between panels.
- **Solution:** Add a canonical `visual_dna` per character in the bible; a single shared prompt-builder that always injects the same DNA; optional per-character stable seed. Prepare (not require) reference-image hook.
- **Risk:** Duplicate logic must be unified carefully to avoid breaking existing tests.
- **Tests:** DNA present for all 6; prompt includes DNA; consistency of seed.

### F-10 — Duplicate prompt-building logic (MAINTAINABILITY, MEDIUM)
- **File/Function:** `storyboard_engine/engine.py::_build_image_prompt` vs `image_engine/prompt_builder.py::build_image_prompt`.
- **Cause:** Both build image prompts; storyboard bakes one into the panel, image engine may rebuild.
- **Impact:** Inconsistent prompts, double maintenance.
- **Solution:** Single source of truth for prompt building (image_engine/prompt_builder), storyboard stores structured fields only.
- **Risk:** Behavior change in what prompt is used. Keep backward-compatible: image engine prefers panel.image_prompt if present.
- **Tests:** prompt equivalence, no formula text in prompt.

### F-11 — No per-stage profiling (OBSERVABILITY, MEDIUM)
- **File/Function:** `app/pipeline.py`.
- **Cause:** Only total `duration_seconds` recorded; per-step timings and per-image timings absent.
- **Impact:** Cannot pinpoint bottlenecks precisely.
- **Solution:** Record `start/end/duration_ms/status` per stage; image engine reports per-panel timings + cache hits/misses/retries.
- **Risk:** None.
- **Tests:** report contains timing fields.

### F-12 — API key exposed in UI (SECURITY, CRITICAL)
- **File/Function:** `app_ui.py` sidebar → `st.success(f"Imọlẹ API key: configured (...{api_key[-4:]})")`.
- **Cause:** Displays last 4 chars of the key.
- **Impact:** Partial secret disclosure in UI. Violates the absolute security rule.
- **Solution:** Never render any part of the key. Show only a neutral "Provider ready / not configured" boolean state.
- **Risk:** None.
- **Tests:** UI/security test asserting no key substring is rendered; logs contain no key.

### F-13 — No cancel/resume (RELIABILITY, MEDIUM)
- **File/Function:** `app/pipeline.py`, `image_engine/engine.py`.
- **Cause:** A failure mid-image restarts everything on re-run (no reuse of already-generated valid assets).
- **Impact:** Wasted time/cauris on retry.
- **Solution:** Combined with F-02 cache: on re-run, reuse valid cached assets (resume). Cancellation via a cooperative flag/callback.
- **Risk:** Complexity; keep minimal for P0.
- **Tests:** resume reuses existing assets; cancel stops cleanly.

### F-14 — Generic error surfacing (UX, MEDIUM)
- **File/Function:** `app_ui.py` `except Exception as e: st.error(f"Pipeline failed: {e}")`.
- **Cause:** Raw exception text to user; could leak internals.
- **Impact:** Poor UX, potential info leak.
- **Solution:** Map to user-friendly messages (panel/stage/reason/retry availability); never show stack trace or secrets.
- **Risk:** None.
- **Tests:** error mapping, no secret in message.

### F-15 — No final quality gate (QUALITY, HIGH)
- **File/Function:** `app/pipeline.py` `_step_final_validation()` — checks coverage + files only.
- **Cause:** No consolidated READY gate (readability, aspect ratio, no-image-text, anti-repetition, PDF validity).
- **Impact:** A manga can be "PASS" while visually broken.
- **Solution:** A `quality_gates` module producing `quality_report.json` + `.md` with all gates; manga marked READY only if all pass.
- **Risk:** May flag existing output as not-ready — that's the point; keep gates advisory + hard where safe.
- **Tests:** each gate PASS/FAIL.

### F-16 — Readability not validated (QUALITY, MEDIUM)
- **File/Function:** `manga_composer/*` — text can overflow panels (bubbles clamped to fixed sizes, definitions to 55px height).
- **Cause:** Fixed-size text boxes; long French text may clip.
- **Impact:** Cut-off text, unreadable formulas.
- **Solution:** Readability validator (text within bounds, min font size, no overlap, formula min size). Combined with dynamic layout to give text more room.
- **Risk:** None (validation only, plus rendering improvements).
- **Tests:** overflow detection, min-size checks.

### F-17 — UI is prototype-grade (UX, MEDIUM)
- **File/Function:** `app_ui.py` — emojis, "AI"/prototype phrasing, no design system, no dark/light, no staged progress.
- **Cause:** Built as a quick test tool.
- **Impact:** Not product-grade.
- **Solution:** Refactor to a professional layout: design tokens (colors/spacing/typography), staged progress display, loading/error/success states, remove decorative emojis and key display.
- **Risk:** Streamlit theming limits; keep scope reasonable for P0.
- **Tests:** limited (UI); focus on security + no-emoji policy where testable.

### F-18 — No cross-domain guarantee (NARRATIVE, MEDIUM)
- **File/Function:** `story_engine/prompts.py`, `knowledge_base` contract (types: concept/definition/formula/example/relationship).
- **Cause:** Prompt is domain-neutral already, but narrative strategy isn't explicitly type-driven.
- **Impact:** Risk of physics-shaped narratives for history/literature.
- **Solution:** Narrative strategy selection based on knowledge element types present; no domain-specific hardcoding.
- **Risk:** Low.
- **Tests:** run narrative on a non-physics synthetic KB (e.g., history events) → valid scenario.

---

## Prioritized Plan (execution order)

| Phase | Findings | Priority |
|-------|----------|----------|
| 1. Performance / Profiling | F-11 | HIGH |
| 2. Image Parallelization | F-01 | HIGH |
| 3. Image Cache (+resume) | F-02, F-03, F-13 | HIGH |
| 4. Character Consistency | F-09, F-10 | HIGH |
| 5. Narrative Engine | F-07, F-18 | HIGH |
| 6. Anti-Repetition | F-08 | MEDIUM |
| 7. Storyboard enrichment | (F-06 prep) | MEDIUM |
| 8. Image Prompt architecture | F-09, F-10 | MEDIUM |
| 9. Format / Mobile / Non-deformation | F-04, F-05 | HIGH |
| 10. Dynamic Layouts | F-06 | MEDIUM |
| 11. Readability Validator | F-16 | MEDIUM |
| 12. Quality Gates | F-15 | HIGH |
| 13. Security | F-12 | CRITICAL |
| 14. UI Hardening + Generation UX + Errors | F-14, F-17 | MEDIUM |

Each phase: implement → run tests → summarize → pause for review. No test deletion. Traceability, formula exactness, and no-image-text rules are invariant across all phases.

---

## Invariants (must never break)

1. Knowledge traceability: ke → scene → panel → asset → page.
2. Critical formula exactness (e.g., `F = m × a`) preserved verbatim in final content.
3. Image model never renders pedagogical text; Manga Composer renders all text.
4. No secrets in logs, artifacts, prompts, or UI.
5. No existing test removed; 0 failures.

---

## Hardening status (updated)

All findings F-01 → F-18 have been addressed. Test suite: **327 passed, 0 failed**.

| Finding | Status | Where |
|---------|--------|-------|
| F-01 Parallel image generation | DONE | `image_engine/engine.py` (bounded ThreadPool) |
| F-02 Image cache | DONE | `image_engine/cache.py` |
| F-03 Fingerprint completeness | DONE | `image_engine/prompt_builder.py` |
| F-04 Image deformation | DONE | `manga_composer/engine.py` `_fit_cover` |
| F-05 Mobile-first format 2:3 | DONE | `contracts/manga_pages.py` (1080×1620) |
| F-06 Dynamic layouts | DONE | `manga_composer/layouts.py` |
| F-07 Narrative arc | DONE | `story_engine/prompts.py` |
| F-08 Anti-repetition | DONE | `storyboard_engine/engine.py` (narrative roles) |
| F-09 Character consistency (visual DNA + seed) | DONE | `characters/bible.py`, `prompt_builder.py` |
| F-10 Single prompt builder | DONE | `storyboard_engine` delegates to `image_engine` |
| F-11 Per-stage profiling | DONE | `pipeline.py` `_timed` + usage tracker |
| F-12 API key exposure | DONE | `app_ui.py` + security tests |
| F-13 Cancel / resume | DONE | cache-based resume + `cancel_check` |
| F-14 Friendly error mapping | DONE | `app/errors.py` |
| F-15 Quality gates | DONE | `app/quality_gates.py` |
| F-16 Readability validation | DONE | `manga_composer/readability.py` |
| F-17 UI hardening | DONE | `app_ui.py` (no emojis, staged states) |
| F-18 Cross-domain narrative | DONE | domain-agnostic prompt + history test |
