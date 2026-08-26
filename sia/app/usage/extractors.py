"""
Usage Extractors — safely read cost/token info from provider responses.

These functions NEVER estimate. They only extract values that are
explicitly present in the provider response. Missing values return None
(which the tracker renders as UNKNOWN).
"""

from typing import Optional


def extract_llm_usage(response: dict) -> dict:
    """
    Extract token/cost usage from an OpenAI-compatible chat response.

    Looks for a 'usage' object with prompt_tokens/completion_tokens/total_tokens.
    Also looks for provider-specific cost fields if present.

    Returns a dict with keys: input_tokens, output_tokens, total_tokens,
    cost_cauris — each None if not present in the response.
    """
    result = {
        "input_tokens": None,
        "output_tokens": None,
        "total_tokens": None,
        "cost_cauris": None,
    }

    if not isinstance(response, dict):
        return result

    usage = response.get("usage")
    if isinstance(usage, dict):
        # OpenAI-compatible token fields
        result["input_tokens"] = usage.get("prompt_tokens") or usage.get("input_tokens")
        result["output_tokens"] = usage.get("completion_tokens") or usage.get("output_tokens")
        result["total_tokens"] = usage.get("total_tokens")
        # Provider-specific cost fields (only if explicitly present)
        cost = _find_cost(usage)
        if cost is not None:
            result["cost_cauris"] = cost

    # Some providers put cost at the top level
    if result["cost_cauris"] is None:
        top_cost = _find_cost(response)
        if top_cost is not None:
            result["cost_cauris"] = top_cost

    return result


def extract_image_usage(response: dict) -> dict:
    """
    Extract cost usage from an image generation response.

    Returns a dict with key: cost_cauris — None if not present.
    """
    result = {"cost_cauris": None}
    if not isinstance(response, dict):
        return result

    cost = _find_cost(response)
    if cost is None:
        # Sometimes nested under 'usage' or 'billing'
        for key in ("usage", "billing", "meta"):
            nested = response.get(key)
            if isinstance(nested, dict):
                cost = _find_cost(nested)
                if cost is not None:
                    break

    result["cost_cauris"] = cost
    return result


def extract_balance(response: dict) -> Optional[float]:
    """
    Extract a balance value from a response if explicitly present.
    Returns None if not available.
    """
    if not isinstance(response, dict):
        return None
    for key in ("balance", "cauris_balance", "remaining_cauris", "credits"):
        val = response.get(key)
        if isinstance(val, (int, float)):
            return float(val)
    return None


def _find_cost(obj: dict) -> Optional[float]:
    """Look for an explicit cost/cauris field. Returns None if absent."""
    if not isinstance(obj, dict):
        return None
    for key in ("cost", "cost_cauris", "cauris", "cauris_cost", "price"):
        val = obj.get(key)
        if isinstance(val, (int, float)):
            return float(val)
    return None
