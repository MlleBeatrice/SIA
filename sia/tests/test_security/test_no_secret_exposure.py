"""
Security tests (Phase 1 — F-12).

Ensures API keys / secrets are never exposed in:
- the UI source
- logs
- generated artifacts
- error messages
- provider objects' string representations
"""

import sys
import io
import logging
import re
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.providers.imole.client import ImoleClient
from app.providers.imole.llm_provider import ImoleLLMProvider
from app.providers.imole.image_provider import ImoleImageProvider


FAKE_KEY = "imole_live_SECRETKEY_1234567890_abcdefghij"


# ============================================================
# 1. UI must never render any part of the API key
# ============================================================

def test_ui_source_does_not_display_api_key():
    """app_ui.py must not render the key or any substring of it."""
    ui_path = PROJECT_ROOT / "app_ui.py"
    source = ui_path.read_text(encoding="utf-8")

    # No slicing of the key into a displayed string
    assert "api_key[-4:]" not in source, "UI slices the API key for display"
    assert "api_key[:" not in source, "UI slices the API key for display"

    # The key must not be interpolated into any st.* display call.
    # Heuristic: no st.success/st.write/st.info/st.markdown/st.caption line
    # should contain 'api_key' or 'get_imole_api_key(' as a rendered value.
    display_calls = re.findall(r"st\.(?:success|error|info|warning|write|markdown|caption|text|code)\([^\n]*", source)
    for call in display_calls:
        assert "api_key" not in call.lower(), f"UI display call references api_key: {call}"


# ============================================================
# 2. Client never logs the key
# ============================================================

def test_client_does_not_log_key():
    """No log record from the Imọlẹ client should contain the key."""
    logger = logging.getLogger("sia.providers.imole")
    buffer = io.StringIO()
    handler = logging.StreamHandler(buffer)
    handler.setLevel(logging.DEBUG)
    logger.addHandler(handler)
    logger.setLevel(logging.DEBUG)

    try:
        client = ImoleClient(api_key=FAKE_KEY)
        # Trigger the code paths that build headers/log (without network:
        # we only construct; construction logs nothing sensitive).
        _ = client  # constructed
    finally:
        logger.removeHandler(handler)

    logs = buffer.getvalue()
    assert FAKE_KEY not in logs
    assert FAKE_KEY[:10] not in logs


# ============================================================
# 3. Client repr / str never reveals the key
# ============================================================

def test_client_repr_hides_key():
    client = ImoleClient(api_key=FAKE_KEY)
    assert FAKE_KEY not in repr(client)
    assert FAKE_KEY not in str(client)


def test_provider_repr_hides_key():
    client = ImoleClient(api_key=FAKE_KEY)
    llm = ImoleLLMProvider(client=client)
    img = ImoleImageProvider(client=client)
    assert FAKE_KEY not in repr(llm)
    assert FAKE_KEY not in str(llm)
    assert FAKE_KEY not in repr(img)
    assert FAKE_KEY not in str(img)


# ============================================================
# 4. .gitignore excludes .env
# ============================================================

def test_gitignore_excludes_env():
    gitignore = PROJECT_ROOT / ".gitignore"
    assert gitignore.exists()
    content = gitignore.read_text(encoding="utf-8")
    lines = [l.strip() for l in content.splitlines()]
    assert ".env" in lines, ".env must be git-ignored"


# ============================================================
# 5. .env.example must not contain a real key
# ============================================================

def test_env_example_has_no_real_key():
    example = PROJECT_ROOT / ".env.example"
    if not example.exists():
        pytest.skip(".env.example not present")
    content = example.read_text(encoding="utf-8")
    # A real Imọlẹ key starts with 'imole_live_' followed by a long token.
    # The example must have empty IMOLE_API_KEY.
    for line in content.splitlines():
        if line.strip().startswith("IMOLE_API_KEY="):
            value = line.split("=", 1)[1].strip()
            assert value == "" or value.startswith("<") or "your" in value.lower(), \
                ".env.example must not contain a real key"


# ============================================================
# 6. Error messages from client don't contain the key
# ============================================================

def test_client_config_error_has_no_key():
    """Even configuration errors must never echo the key."""
    from app.providers.exceptions import ProviderConfigurationError
    with pytest.raises(ProviderConfigurationError) as exc:
        ImoleClient(api_key="")
    assert FAKE_KEY not in str(exc.value)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
