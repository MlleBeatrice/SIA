"""
Imọlẹ API Client — Shared HTTP layer.

Handles authentication, requests, error mapping, and timeouts.
Both ImoleLLMProvider and ImoleImageProvider use this client.

API Documentation: https://imole.app/docs/api
Base URL: https://api.imole.app/v1
"""

import json
import time
import logging
from typing import Optional

import requests

from app.providers.ssl_utils import get_ca_bundle

from app.providers.exceptions import (
    ProviderAuthenticationError,
    ProviderConfigurationError,
    ProviderQuotaError,
    ProviderRateLimitError,
    ProviderRequestError,
    ProviderResponseError,
    ProviderServerError,
    ProviderTimeoutError,
)

logger = logging.getLogger("sia.providers.imole")


class ImoleClient:
    """
    HTTP client for the Imọlẹ API.

    Responsibilities:
    - Authentication via Bearer token
    - Request construction and sending
    - Error mapping (HTTP codes → provider exceptions)
    - Timeout management
    - Logging (never logs secrets)
    """

    BASE_URL = "https://api.imole.app/v1"
    DEFAULT_TIMEOUT = 120  # seconds — image generation can be slow

    def __init__(self, api_key: str, base_url: str = None, timeout: int = None):
        """
        Initialize the Imọlẹ client.

        Args:
            api_key: The IMOLE_API_KEY (from environment variable).
            base_url: Override base URL (for testing).
            timeout: Request timeout in seconds.

        Raises:
            ProviderConfigurationError: If api_key is empty.
        """
        if not api_key:
            raise ProviderConfigurationError(
                "IMOLE_API_KEY is not configured. "
                "Set it in your .env file or as an environment variable. "
                "Get your key at: https://imole.app/api"
            )

        self._api_key = api_key
        self._base_url = (base_url or self.BASE_URL).rstrip("/")
        self._timeout = timeout or self.DEFAULT_TIMEOUT
        # CA bundle combining certifi roots + Windows system roots.
        # This handles local HTTPS-inspecting antivirus (e.g., Avast Web Shield)
        # WITHOUT disabling SSL verification.
        bundle = get_ca_bundle()
        self._verify = bundle if bundle else True

    def post(self, endpoint: str, payload: dict) -> dict:
        """
        Send a POST request to the Imọlẹ API.

        Args:
            endpoint: API path (e.g., "/chat/completions", "/images/generations").
            payload: Request body as a dictionary.

        Returns:
            Parsed JSON response as a dictionary.

        Raises:
            ProviderAuthenticationError: HTTP 401
            ProviderQuotaError: HTTP 402
            ProviderRateLimitError: HTTP 429
            ProviderRequestError: HTTP 400
            ProviderServerError: HTTP 5xx
            ProviderTimeoutError: On timeout
            ProviderResponseError: On unexpected response format
        """
        url = f"{self._base_url}{endpoint}"
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }

        logger.info(
            "Imọlẹ API request: POST %s (timeout=%ds)",
            endpoint, self._timeout
        )
        start_time = time.time()

        try:
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=self._timeout,
                verify=self._verify,
            )
        except requests.exceptions.Timeout:
            raise ProviderTimeoutError(
                f"Imọlẹ API request timed out after {self._timeout}s "
                f"(endpoint: {endpoint})"
            )
        except requests.exceptions.ConnectionError as e:
            raise ProviderServerError(
                f"Could not connect to Imọlẹ API: {e}"
            )
        except requests.exceptions.RequestException as e:
            raise ProviderResponseError(
                f"Unexpected request error: {e}"
            )

        duration = time.time() - start_time
        logger.info(
            "Imọlẹ API response: %d (%s) in %.2fs",
            response.status_code, endpoint, duration
        )

        # Map HTTP errors to provider exceptions
        self._check_status(response, endpoint)

        # Parse response
        return self._parse_response(response, endpoint)

    def get(self, endpoint: str) -> dict:
        """
        Send a GET request to the Imọlẹ API.

        Args:
            endpoint: API path.

        Returns:
            Parsed JSON response.
        """
        url = f"{self._base_url}{endpoint}"
        headers = {
            "Authorization": f"Bearer {self._api_key}",
        }

        try:
            response = requests.get(url, headers=headers, timeout=self._timeout,
                                     verify=self._verify)
        except requests.exceptions.Timeout:
            raise ProviderTimeoutError(
                f"Imọlẹ API GET timed out (endpoint: {endpoint})"
            )
        except requests.exceptions.RequestException as e:
            raise ProviderResponseError(f"Request error: {e}")

        self._check_status(response, endpoint)
        return self._parse_response(response, endpoint)

    def get_raw(self, endpoint: str) -> bytes:
        """
        Send a GET request and return raw bytes (for downloading images).

        Args:
            endpoint: API path.

        Returns:
            Raw bytes of the response body.
        """
        url = f"{self._base_url}{endpoint}"
        headers = {
            "Authorization": f"Bearer {self._api_key}",
        }

        try:
            response = requests.get(
                url, headers=headers, timeout=self._timeout, stream=True,
                verify=self._verify
            )
        except requests.exceptions.Timeout:
            raise ProviderTimeoutError(
                f"Imọlẹ download timed out (endpoint: {endpoint})"
            )
        except requests.exceptions.RequestException as e:
            raise ProviderResponseError(f"Download error: {e}")

        self._check_status(response, endpoint)
        return response.content

    def _check_status(self, response: requests.Response, endpoint: str):
        """Map HTTP status codes to provider exceptions."""
        status = response.status_code

        if 200 <= status < 300:
            return  # Success

        # Try to extract error message from response body
        error_body = ""
        try:
            error_data = response.json()
            error_body = error_data.get("error", {}).get("message", "")
            if not error_body:
                error_body = str(error_data)
        except (json.JSONDecodeError, AttributeError):
            error_body = response.text[:200] if response.text else ""

        if status == 400:
            raise ProviderRequestError(
                f"Bad request to {endpoint}: {error_body}"
            )
        elif status == 401:
            raise ProviderAuthenticationError(
                "Imọlẹ API key is invalid or revoked. "
                "Check your IMOLE_API_KEY environment variable."
            )
        elif status == 402:
            raise ProviderQuotaError(
                "Insufficient cauris balance on your Imọlẹ account. "
                "Top up at: https://imole.app"
            )
        elif status == 429:
            retry_after = response.headers.get("Retry-After")
            retry_seconds = int(retry_after) if retry_after else None
            raise ProviderRateLimitError(
                "Imọlẹ API rate limit reached. Please wait before retrying.",
                retry_after=retry_seconds,
            )
        elif 500 <= status < 600:
            raise ProviderServerError(
                f"Imọlẹ server error ({status}) on {endpoint}: {error_body}"
            )
        else:
            raise ProviderResponseError(
                f"Unexpected HTTP {status} from {endpoint}: {error_body}"
            )

    def _parse_response(self, response: requests.Response, endpoint: str) -> dict:
        """Parse JSON response body."""
        content_type = response.headers.get("Content-Type", "")

        # Some image endpoints may return binary data
        if "application/json" in content_type or "json" in content_type:
            try:
                return response.json()
            except json.JSONDecodeError as e:
                raise ProviderResponseError(
                    f"Invalid JSON from {endpoint}: {e}"
                )

        # For non-JSON responses, return a wrapper
        return {
            "_raw_content": True,
            "content_type": content_type,
            "data": response.content,
            "status_code": response.status_code,
        }
