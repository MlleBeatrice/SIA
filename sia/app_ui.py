"""
Story Intelligence Academy — Local web UI.

A local Streamlit interface to:
- Upload a PDF (or use the test fixture)
- Run the full pipeline
- View the generated manga pages and download the final PDF

Run with:
    streamlit run app_ui.py

This is a LOCAL tool. No cloud, no database, no accounts.

Design notes:
- Security (F-12): the API key is never displayed, in whole or in part.
- Errors (F-14): failures are mapped to friendly, secret-free messages.
- UI (F-17): neutral, product-grade layout; no decorative emojis.
"""

import sys
import time
from pathlib import Path
from datetime import datetime

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))

from app.config import load_env, get_imole_api_key
from app.providers.llm import get_llm_provider
from app.providers.image import get_image_provider
from app.pipeline import Pipeline
from app.errors import to_user_message

load_env()


# ============================================================
# Page config & light design tokens
# ============================================================

st.set_page_config(
    page_title="Story Intelligence Academy",
    layout="wide",
)

# Minimal design tokens for a neutral, consistent look.
st.markdown(
    """
    <style>
      .sia-metric { font-size: 0.9rem; color: #444; }
      .stButton>button { border-radius: 6px; font-weight: 600; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Story Intelligence Academy")
st.caption("Transform a pedagogical document into an educational manga.")


# ============================================================
# Sidebar: configuration
# ============================================================

with st.sidebar:
    st.header("Configuration")

    # SECURITY (F-12): never display any part of the API key.
    provider_ready = bool(get_imole_api_key())
    if provider_ready:
        st.success("Provider: ready")
    else:
        st.error("Provider: not configured")

    st.divider()
    st.subheader("Pipeline")
    st.write("PDF, Knowledge, Story, Storyboard, Images, Manga")
    st.divider()
    st.caption(
        "Full generation with the real provider can take several minutes; "
        "image generation is the slow stage."
    )


# ============================================================
# Input: PDF selection
# ============================================================

st.header("1. Choose a document")

col1, col2 = st.columns(2)
with col1:
    uploaded = st.file_uploader("Upload a pedagogical PDF", type=["pdf"])
with col2:
    use_fixture = st.checkbox(
        "Use the test fixture (Newton physics)",
        value=(uploaded is None),
    )

pdf_path = None
if uploaded is not None:
    tmp_dir = Path("data/input")
    tmp_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = tmp_dir / uploaded.name
    with open(pdf_path, "wb") as f:
        f.write(uploaded.getbuffer())
    st.info(f"Uploaded: {uploaded.name}")
elif use_fixture:
    fixture = Path("tests/fixtures/test_physics.pdf")
    if fixture.exists():
        pdf_path = fixture
        st.info("Using test fixture: test_physics.pdf")
    else:
        st.warning("Test fixture not found.")


# ============================================================
# Run pipeline
# ============================================================

st.header("2. Generate")

STAGES = [
    "PDF Processor", "Knowledge Engine", "Story Engine",
    "Storyboard Engine", "Image Engine", "Manga Composer", "Final Validation",
]

if st.button("Generate manga", type="primary",
             disabled=(pdf_path is None or not provider_ready)):
    if pdf_path is None:
        st.error("Please choose a PDF first.")
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = f"data/output/ui_run_{timestamp}"

        progress = st.progress(0, text="Starting")
        try:
            llm = get_llm_provider()
            image_provider = get_image_provider()
            pipeline = Pipeline(llm, image_provider, output_dir=output_dir)

            with st.spinner("Running the full pipeline. This can take several minutes."):
                start = time.time()
                report = pipeline.run(str(pdf_path))
                elapsed = time.time() - start

            progress.progress(100, text="Done")

            st.session_state["report"] = report
            st.session_state["output_dir"] = output_dir
            st.session_state["elapsed"] = elapsed

        except Exception as e:
            # F-14: friendly, secret-free message. Never show a stack trace.
            info = to_user_message(exception=e)
            st.error(info["message"])


# ============================================================
# Display results
# ============================================================

if "report" in st.session_state:
    report = st.session_state["report"]
    output_dir = Path(st.session_state["output_dir"])
    elapsed = st.session_state.get("elapsed", 0)

    st.header("3. Result")

    status = report.get("status")
    if status == "PASS":
        ready = report.get("ready", True)
        if ready:
            st.success(f"Completed in {elapsed:.0f}s. Manga is ready.")
        else:
            st.warning(f"Completed in {elapsed:.0f}s, but some quality checks did not pass.")
    elif status == "CANCELLED":
        st.info("Generation was cancelled. Already-generated images are cached and will be reused on retry.")
    else:
        # F-14: mapped message instead of raw exception text.
        info = to_user_message(report=report)
        st.error(info["message"])

    # Per-stage profiling (F-11)
    stages = report.get("stages", [])
    if stages:
        with st.expander("Stage timings"):
            for s in stages:
                st.write(f"{s['stage']}: {s['duration_ms']} ms ({s['status']})")

    # Metrics
    steps = report.get("steps", {})
    ke = steps.get("knowledge_engine", {})
    sb = steps.get("storyboard_engine", {})
    mc = steps.get("manga_composer", {})
    ie = steps.get("image_engine", {})

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Knowledge elements", ke.get("total_elements", 0))
    m2.metric("Formulas", ke.get("formulas", 0))
    m3.metric("Panels", sb.get("panels", 0))
    m4.metric("Pages", mc.get("pages_generated", 0))
    m5.metric("Cache hits", ie.get("cache_hits", 0))

    # Quality gates (F-15)
    quality = report.get("quality_gates")
    if quality:
        with st.expander("Quality gates"):
            for g in quality.get("gates", []):
                mark = "PASS" if g["passed"] else "FAIL"
                st.write(f"[{mark}] {g['gate']} ({g['severity']}): {g['detail']}")

    # Manga pages
    if status == "PASS":
        st.subheader("Manga pages")
        pages_dir = output_dir / "pages"
        if pages_dir.exists():
            for pf in sorted(pages_dir.glob("page_*.png")):
                st.image(str(pf), caption=pf.name, use_container_width=True)

        pdf_final = output_dir / "pdf" / "manga_final.pdf"
        if pdf_final.exists():
            st.subheader("Download")
            with open(pdf_final, "rb") as f:
                st.download_button(
                    "Download the manga (PDF)",
                    data=f.read(),
                    file_name="manga_final.pdf",
                    mime="application/pdf",
                )

    with st.expander("Debug — intermediate artifacts (internal JSON)"):
        st.caption("Internal representations, not the final product.")
        import json
        for name in ["knowledge_base.json", "scenario.json", "storyboard.json"]:
            p = output_dir / name
            if p.exists():
                st.markdown(f"**{name}**")
                with open(p, "r", encoding="utf-8") as f:
                    st.json(json.load(f), expanded=False)
