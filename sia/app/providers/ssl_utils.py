"""
SSL Utilities — Build a CA bundle that works even behind
local HTTPS-inspecting antivirus/proxies (e.g., Avast Web Shield).

SECURITY NOTE:
This module NEVER disables SSL verification. It builds a combined
CA bundle from:
  1. certifi's standard root certificates
  2. the Windows system certificate store (which includes any locally
     installed root CA such as an antivirus's SSL-scanning root)

This means we still verify the server certificate — we simply trust
the same roots that the operating system already trusts.
"""

import logging
import ssl
import tempfile
from pathlib import Path

logger = logging.getLogger("sia.providers.ssl")

_CACHED_BUNDLE_PATH = None


def get_ca_bundle() -> str:
    """
    Return a path to a CA bundle usable by `requests` (verify=...).

    Combines certifi roots + Windows system roots into a temp PEM file.
    Falls back to certifi alone if the Windows store cannot be read.

    Returns:
        Path to a PEM bundle file (string).
    """
    global _CACHED_BUNDLE_PATH
    if _CACHED_BUNDLE_PATH and Path(_CACHED_BUNDLE_PATH).exists():
        return _CACHED_BUNDLE_PATH

    pem_parts = []

    # 1. certifi standard roots
    try:
        import certifi
        pem_parts.append(Path(certifi.where()).read_text(encoding="utf-8"))
    except Exception as e:
        logger.warning("Could not load certifi bundle: %s", e)

    # 2. Windows system roots (includes locally installed AV/proxy roots)
    windows_pems = _load_windows_roots()
    if windows_pems:
        pem_parts.append(windows_pems)
        logger.info("Added Windows system root certificates to CA bundle.")

    combined = "\n".join(p for p in pem_parts if p)

    if not combined.strip():
        # Fallback: let requests use its default
        return None

    # Write to a temp file
    tmp = tempfile.NamedTemporaryFile(
        mode="w", suffix=".pem", delete=False, encoding="utf-8"
    )
    tmp.write(combined)
    tmp.close()
    _CACHED_BUNDLE_PATH = tmp.name
    return _CACHED_BUNDLE_PATH


def _load_windows_roots() -> str:
    """
    Load root certificates from the Windows certificate store.

    Uses ssl.enum_certificates which is available on Windows.
    Returns a PEM-formatted string of all trusted roots.
    """
    pems = []
    try:
        for store_name in ("ROOT", "CA"):
            try:
                for cert_bytes, encoding, trust in ssl.enum_certificates(store_name):
                    if encoding == "x509_asn":
                        try:
                            pem = ssl.DER_cert_to_PEM_cert(cert_bytes)
                            pems.append(pem)
                        except Exception:
                            continue
            except Exception:
                continue
    except AttributeError:
        # ssl.enum_certificates only exists on Windows
        return ""
    except Exception as e:
        logger.warning("Could not enumerate Windows certificates: %s", e)
        return ""

    return "\n".join(pems)
