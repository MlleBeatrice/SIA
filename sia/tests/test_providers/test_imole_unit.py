"""
Unit Tests for Imọlẹ Provider — No real API calls.

Tests:
1. Missing API key produces clear error
2. Configuration is correctly loaded
3. Request parameters are correctly constructed
4. Authorization headers are built without exposing the key
5. HTTP errors are correctly mapped to provider exceptions
6. API responses are correctly normalized
7. No secrets appear in logs
8. ImoleLLMProvider respects the LLMProvider interface
9. ImoleImageProvider respects the ImageProvider interface
"""

import sys
import json
import pytest
import logging
from pathlib import Path
from unittest.mock import patch, MagicMock

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.providers.exceptions import (
    ProviderConfigurationError,
    ProviderAuthenticationError,
    ProviderQuotaError,
    ProviderRateLimitError,
    ProviderRequestError,
    ProviderResponseError,
    ProviderServerError,
    ProviderTimeoutError,
)
from app.providers.imole.client import ImoleClient
from app.providers.imole.llm_provider import ImoleLLMProvider
from app.providers.imole.image_provider import ImoleImageProvider
from app.providers.llm.base import LLMProvider
from app.providers.image.base import ImageProvider


# ============================================================
# TEST 1: Missing API key produces clear error
# ============================================================

def test_missing_api_key_raises_configuration_error():
    """An empty API key should raise ProviderConfigurationError."""
    with pytest.raises(ProviderConfigurationError) as exc_info:
        ImoleClient(api_key="")
    assert "IMOLE_API_KEY" in str(exc_info.value)

    with pytest.raises(ProviderConfigurationError):
        ImoleClient(api_key=None)


# ============================================================
# TEST 2: Configuration is correctly loaded
# ============================================================

def test_client_stores_configuration():
    """Client should store base_url and timeout correctly."""
    client = ImoleClient(api_key="test_key_123", base_url="https://custom.url/v1", timeout=30)
    assert client._base_url == "https://custom.url/v1"
    assert client._timeout == 30


def test_llm_provider_default_model():
    """LLM provider should use default model if none specified."""
    client = ImoleClient(api_key="test_key")
    provider = ImoleLLMProvider(client=client)
    assert provider.model == "gpt-5.6-luna"


def test_llm_provider_custom_model():
    """LLM provider should accept a custom model."""
    client = ImoleClient(api_key="test_key")
    provider = ImoleLLMProvider(client=client, model="gpt-5.6-terra")
    assert provider.model == "gpt-5.6-terra"


def test_image_provider_default_model():
    """Image provider should use default model if none specified."""
    client = ImoleClient(api_key="test_key")
    provider = ImoleImageProvider(client=client)
    assert provider.model == "imole-image"


# ============================================================
# TEST 3: Request parameters are correctly constructed
# ============================================================

def test_llm_generate_builds_correct_payload():
    """generate() should construct proper Chat Completions payload."""
    client = ImoleClient(api_key="test_key")
    provider = ImoleLLMProvider(client=client, model="gpt-5.6-luna")

    mock_response = {
        "choices": [
            {"message": {"content": "Test response"}}
        ]
    }

    with patch.object(client, "post", return_value=mock_response) as mock_post:
        result = provider.generate("You are helpful.", "Hello")

        mock_post.assert_called_once()
        call_args = mock_post.call_args
        endpoint = call_args[0][0]
        payload = call_args[0][1]

        assert endpoint == "/chat/completions"
        assert payload["model"] == "gpt-5.6-luna"
        assert payload["messages"][0]["role"] == "system"
        assert payload["messages"][0]["content"] == "You are helpful."
        assert payload["messages"][1]["role"] == "user"
        assert payload["messages"][1]["content"] == "Hello"
        assert payload["stream"] is False


def test_llm_structured_generate_adds_response_format():
    """structured_generate() should add response_format for JSON output."""
    client = ImoleClient(api_key="test_key")
    provider = ImoleLLMProvider(client=client)

    mock_response = {
        "choices": [
            {"message": {"content": '{"test": true}'}}
        ]
    }

    with patch.object(client, "post", return_value=mock_response) as mock_post:
        result = provider.structured_generate("Return JSON.", "Give me data")

        payload = mock_post.call_args[0][1]
        assert payload["response_format"] == {"type": "json_object"}
        assert result == {"test": True}


def test_image_generate_builds_correct_payload():
    """generate_image() should construct proper image generation payload."""
    client = ImoleClient(api_key="test_key")
    provider = ImoleImageProvider(client=client)

    mock_response = {
        "data": [{"url": "https://example.com/image.png"}]
    }

    with patch.object(client, "post", return_value=mock_response) as mock_post:
        result = provider.generate_image(
            prompt="A manga character",
            width=1024,
            height=1024,
            style="retro_anime",
            seed=42,
        )

        payload = mock_post.call_args[0][1]
        assert payload["model"] == "imole-image"
        assert payload["prompt"] == "A manga character"
        assert payload["workflow"] == "retro_anime"
        assert payload["orientation"] == "square"
        assert payload["seed"] == 42
        assert payload["output_format"] == "png"


def test_image_orientation_mapping():
    """Orientation should be determined from width/height."""
    client = ImoleClient(api_key="test_key")
    provider = ImoleImageProvider(client=client)

    assert provider._determine_orientation(1024, 1024) == "square"
    assert provider._determine_orientation(1920, 1080) == "landscape"
    assert provider._determine_orientation(1080, 1920) == "portrait"


def test_image_resolution_mapping():
    """Resolution tier should be determined from dimensions."""
    client = ImoleClient(api_key="test_key")
    provider = ImoleImageProvider(client=client)

    assert provider._determine_resolution(512, 512) == "hd"
    assert provider._determine_resolution(1024, 1024) == "hd"
    assert provider._determine_resolution(1920, 1080) == "fullhd"
    assert provider._determine_resolution(2560, 1440) == "2k"


# ============================================================
# TEST 4: Headers don't expose the key
# ============================================================

def test_headers_use_bearer_format():
    """The Authorization header should use Bearer format."""
    client = ImoleClient(api_key="sk_test_secret_key_12345")

    # We verify the key is stored but never logged
    # The actual header construction happens in post() method
    # We mock requests.post to capture the headers
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.headers = {"Content-Type": "application/json"}
    mock_resp.json.return_value = {"result": "ok"}

    with patch("requests.post", return_value=mock_resp) as mock_post:
        client.post("/test", {"data": "test"})

        call_headers = mock_post.call_args[1]["headers"]
        assert call_headers["Authorization"] == "Bearer sk_test_secret_key_12345"
        assert call_headers["Content-Type"] == "application/json"


# ============================================================
# TEST 5: HTTP errors are correctly mapped
# ============================================================

def test_401_raises_authentication_error():
    """HTTP 401 should raise ProviderAuthenticationError."""
    client = ImoleClient(api_key="test_key")

    mock_resp = MagicMock()
    mock_resp.status_code = 401
    mock_resp.json.return_value = {"error": {"message": "Invalid key"}}
    mock_resp.text = "Invalid key"

    with patch("requests.post", return_value=mock_resp):
        with pytest.raises(ProviderAuthenticationError):
            client.post("/test", {})


def test_402_raises_quota_error():
    """HTTP 402 should raise ProviderQuotaError."""
    client = ImoleClient(api_key="test_key")

    mock_resp = MagicMock()
    mock_resp.status_code = 402
    mock_resp.json.return_value = {"error": {"message": "Insufficient balance"}}
    mock_resp.text = "Insufficient balance"

    with patch("requests.post", return_value=mock_resp):
        with pytest.raises(ProviderQuotaError):
            client.post("/test", {})


def test_429_raises_rate_limit_error():
    """HTTP 429 should raise ProviderRateLimitError."""
    client = ImoleClient(api_key="test_key")

    mock_resp = MagicMock()
    mock_resp.status_code = 429
    mock_resp.headers = {"Retry-After": "30"}
    mock_resp.json.return_value = {}
    mock_resp.text = ""

    with patch("requests.post", return_value=mock_resp):
        with pytest.raises(ProviderRateLimitError) as exc_info:
            client.post("/test", {})
        assert exc_info.value.retry_after == 30


def test_400_raises_request_error():
    """HTTP 400 should raise ProviderRequestError."""
    client = ImoleClient(api_key="test_key")

    mock_resp = MagicMock()
    mock_resp.status_code = 400
    mock_resp.json.return_value = {"error": {"message": "Bad request"}}
    mock_resp.text = "Bad request"

    with patch("requests.post", return_value=mock_resp):
        with pytest.raises(ProviderRequestError):
            client.post("/test", {})


def test_500_raises_server_error():
    """HTTP 5xx should raise ProviderServerError."""
    client = ImoleClient(api_key="test_key")

    mock_resp = MagicMock()
    mock_resp.status_code = 500
    mock_resp.json.return_value = {}
    mock_resp.text = "Internal Server Error"

    with patch("requests.post", return_value=mock_resp):
        with pytest.raises(ProviderServerError):
            client.post("/test", {})


def test_timeout_raises_timeout_error():
    """A timeout should raise ProviderTimeoutError."""
    import requests as req
    client = ImoleClient(api_key="test_key", timeout=1)

    with patch("requests.post", side_effect=req.exceptions.Timeout("timed out")):
        with pytest.raises(ProviderTimeoutError):
            client.post("/test", {})


# ============================================================
# TEST 6: Responses are correctly normalized
# ============================================================

def test_llm_extracts_text_from_response():
    """LLM provider should extract text from Chat Completions format."""
    client = ImoleClient(api_key="test_key")
    provider = ImoleLLMProvider(client=client)

    mock_response = {
        "choices": [
            {"message": {"content": "Hello, this is the response."}}
        ]
    }

    with patch.object(client, "post", return_value=mock_response):
        result = provider.generate("System", "User")
        assert result == "Hello, this is the response."


def test_llm_structured_parses_json():
    """structured_generate should parse JSON from the response content."""
    client = ImoleClient(api_key="test_key")
    provider = ImoleLLMProvider(client=client)

    json_content = json.dumps({"name": "Force", "type": "concept"})
    mock_response = {
        "choices": [
            {"message": {"content": json_content}}
        ]
    }

    with patch.object(client, "post", return_value=mock_response):
        result = provider.structured_generate("Return JSON", "Extract")
        assert result == {"name": "Force", "type": "concept"}


def test_llm_invalid_json_raises_value_error():
    """structured_generate should raise ValueError for invalid JSON."""
    client = ImoleClient(api_key="test_key")
    provider = ImoleLLMProvider(client=client)

    mock_response = {
        "choices": [
            {"message": {"content": "This is not JSON {{"}}
        ]
    }

    with patch.object(client, "post", return_value=mock_response):
        with pytest.raises(ValueError) as exc_info:
            provider.structured_generate("Return JSON", "Extract")
        assert "invalid JSON" in str(exc_info.value)


def test_image_normalizes_data_response():
    """Image provider should normalize data-array responses."""
    client = ImoleClient(api_key="test_key")
    provider = ImoleImageProvider(client=client)

    mock_response = {
        "data": [{"url": "https://cdn.imole.app/img/12345.png"}]
    }

    with patch.object(client, "post", return_value=mock_response):
        result = provider.generate_image("A manga character")
        assert result["image_url"] == "https://cdn.imole.app/img/12345.png"
        assert result["provider"] == "imole"
        assert result["model"] == "imole-image"


# ============================================================
# TEST 7: No secrets in logs
# ============================================================

def test_no_api_key_in_logs(caplog):
    """The API key should never appear in log output."""
    secret_key = "sk_live_super_secret_key_never_log_this"
    client = ImoleClient(api_key=secret_key)

    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.headers = {"Content-Type": "application/json"}
    mock_resp.json.return_value = {"choices": [{"message": {"content": "ok"}}]}

    with caplog.at_level(logging.DEBUG):
        with patch("requests.post", return_value=mock_resp):
            provider = ImoleLLMProvider(client=client)
            provider.generate("System", "User")

    # Check that the secret key does NOT appear in any log record
    for record in caplog.records:
        assert secret_key not in record.getMessage()


# ============================================================
# TEST 8: ImoleLLMProvider respects LLMProvider interface
# ============================================================

def test_imole_llm_implements_interface():
    """ImoleLLMProvider must be a proper subclass of LLMProvider."""
    client = ImoleClient(api_key="test_key")
    provider = ImoleLLMProvider(client=client)
    assert isinstance(provider, LLMProvider)
    assert hasattr(provider, "generate")
    assert hasattr(provider, "structured_generate")


# ============================================================
# TEST 9: ImoleImageProvider respects ImageProvider interface
# ============================================================

def test_imole_image_implements_interface():
    """ImoleImageProvider must be a proper subclass of ImageProvider."""
    client = ImoleClient(api_key="test_key")
    provider = ImoleImageProvider(client=client)
    assert isinstance(provider, ImageProvider)
    assert hasattr(provider, "generate_image")


# ============================================================
# Run
# ============================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
