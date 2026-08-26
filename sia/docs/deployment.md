# Deploying SIA on Streamlit Community Cloud (free)

The UI (`app_ui.py`) can be hosted for free on **Streamlit Community Cloud**.
Every push to `main` redeploys automatically, so you can iterate live.

## Prerequisites

- The repo is on GitHub (already: `MlleBeatrice/SIA`).
- You have an Imọlẹ API key.

## One-time setup

1. Go to https://share.streamlit.io and sign in with GitHub.
2. Click **Create app** → **Deploy a public app from GitHub**.
3. Fill in:
   - **Repository**: `MlleBeatrice/SIA`
   - **Branch**: `main`
   - **Main file path**: `sia/app_ui.py`   ← the app lives in the `sia/` subfolder
   - **Python version**: `3.13` (do NOT pick 3.14 — not supported yet)
4. Open **Advanced settings → Secrets** and paste (with your real key):

   ```toml
   LLM_PROVIDER = "imole"
   IMAGE_PROVIDER = "imole"
   IMOLE_API_KEY = "your-real-key"
   IMOLE_BASE_URL = "https://api.imole.app/v1"
   IMOLE_TEXT_MODEL = "gpt-5.6-luna"
   IMOLE_IMAGE_MODEL = "imole-image"
   ```

5. Click **Deploy**.

## How secrets work

- Streamlit Cloud has **no `.env` file**. Secrets are read from `st.secrets`.
- `app/config.load_env()` loads `.env` locally **and** falls back to
  `st.secrets` on the cloud, so the same code works in both places.
- Never commit a real key. Use `.streamlit/secrets.toml.example` as a template;
  the real `.streamlit/secrets.toml` is git-ignored.

## Dependencies

Streamlit Cloud installs from `sia/requirements.txt` (next to the app file).

## Free-tier limits (be aware)

- ~1 GB RAM, shared CPU, and an inactivity sleep.
- The **full pipeline** (LLM + image generation) takes several minutes and is
  memory-hungry; it may be slow or hit limits on the free tier.
- Good for demoing the UI and light tests. For heavy, regular generation,
  move to a paid host (Render, Railway, a small VM, etc.) later.

## Local run

```bash
cd sia
streamlit run app_ui.py
```

Optionally copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`
for a local secrets file, or keep using `.env`.
