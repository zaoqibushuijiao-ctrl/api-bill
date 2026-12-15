"""Core cost estimation for api-bill.

Standard-library only, zero dependencies. Prices are USD per 1M tokens.
Built-in prices were checked on PRICE_CHECKED_DATE; always verify against
the provider's official pricing page before relying on an estimate.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path

PRICE_CHECKED_DATE = "2026-12-15"

# USD per 1,000,000 tokens. Checked 2026-12-15; official site prevails.
# example-* entries are editable placeholders, NOT a real vendor's prices:
# replace them with prices you verified yourself.
DEFAULT_PRICES: dict[str, dict] = {
    "deepseek-flash": {
        "input": 0.15, "output": 0.60,
        "peak_input": 0.30, "peak_output": 1.20,
        "example": False,
    },
    "deepseek-v4-pro": {
        "input": 0.66, "output": 1.98,
        "peak_input": 1.32, "peak_output": 3.96,
        "example": False,
    },
    "example-cheap": {
        "input": 0.10, "output": 0.40,
        "peak_input": 0.10, "peak_output": 0.40,
        "example": True,
    },
    "example-pro": {
        "input": 1.00, "output": 4.00,
        "peak_input": 1.00, "peak_output": 4.00,
        "example": True,
    },
}

_PRICE_KEYS = ("input", "output", "peak_input", "peak_output")


def _validate_entry(name: str, entry) -> dict:
    if not isinstance(entry, dict):
        raise ValueError(f"price entry for {name!r} must be an object")
    out = {}
    for key in ("input", "output"):
        if key not in entry:
            raise ValueError(f"price entry for {name!r} is missing {key!r}")
    for key in _PRICE_KEYS:
        if key in entry:
            value = entry[key]
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{name}.{key} must be a number")
            if value < 0:
                raise ValueError(f"{name}.{key} must not be negative")
            out[key] = float(value)
    # Peak prices default to the off-peak prices when not given.
    out.setdefault("peak_input", out["input"])
    out.setdefault("peak_output", out["output"])
    out["example"] = bool(entry.get("example", False))
    return out


def load_prices(path: str | Path | None = None) -> dict[str, dict]:
    """Return the price table, optionally merged with a custom JSON file.

    Custom file format (USD per 1M tokens); entries override built-ins with
    the same name and may add new models::

        {
          "my-model": {"input": 0.5, "output": 1.5,
                       "peak_input": 1.0, "peak_output": 3.0},
          "deepseek-flash": {"input": 0.15, "output": 0.60}
        }

    A top-level ``{"models": {...}}`` wrapper is also accepted.
    ``peak_input`` / ``peak_output`` are optional (default: off-peak price).
    """
    prices = copy.deepcopy(DEFAULT_PRICES)
    if path is None:
        return prices
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(data, dict) and isinstance(data.get("models"), dict):
        data = data["models"]
    if not isinstance(data, dict) or not data:
        raise ValueError("custom prices must be a non-empty JSON object")
    for name, entry in data.items():
        prices[str(name)] = _validate_entry(str(name), entry)
    return prices


def _check_tokens(*values: float) -> None:
    for v in values:
        if v < 0:
            raise ValueError("token counts and request counts must not be negative")


def estimate(model: str, input_tokens: float, output_tokens: float,
             peak: bool = False, prices: dict | None = None) -> dict:
    """Estimate the cost of one batch of input/output tokens for a model."""
    prices = prices if prices is not None else load_prices()
    if model not in prices:
        known = ", ".join(sorted(prices))
        raise ValueError(f"unknown model {model!r}; known models: {known}")
    _check_tokens(input_tokens, output_tokens)
    p = prices[model]
    in_price = p["peak_input"] if peak else p["input"]
    out_price = p["peak_output"] if peak else p["output"]
    input_cost = input_tokens / 1_000_000 * in_price
    output_cost = output_tokens / 1_000_000 * out_price
    return {
        "model": model,
        "example": bool(p.get("example", False)),
        "peak": bool(peak),
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "input_price_per_1m": in_price,
        "output_price_per_1m": out_price,
        "input_cost_usd": round(input_cost, 6),
        "output_cost_usd": round(output_cost, 6),
        "total_cost_usd": round(input_cost + output_cost, 6),
    }


def estimate_all(input_tokens: float, output_tokens: float,
                 peak: bool = False, prices: dict | None = None) -> list[dict]:
    """Estimate every model, sorted cheapest first."""
    prices = prices if prices is not None else load_prices()
    results = [estimate(m, input_tokens, output_tokens, peak, prices)
               for m in prices]
    return sorted(results, key=lambda r: r["total_cost_usd"])


def cheapest(results: list[dict]) -> dict | None:
    """Return the cheapest result dict, or None for an empty list."""
    return min(results, key=lambda r: r["total_cost_usd"]) if results else None


def monthly_estimate(model: str, requests_per_day: float,
                     input_per_request: float, output_per_request: float,
                     peak: bool = False, days: int = 30,
                     prices: dict | None = None) -> dict:
    """Estimate daily/monthly cost from requests-per-day (month = 30 days)."""
    _check_tokens(requests_per_day, input_per_request, output_per_request)
    if days <= 0:
        raise ValueError("days must be positive")
    daily = estimate(model, requests_per_day * input_per_request,
                     requests_per_day * output_per_request, peak, prices)
    return {
        **daily,
        "requests_per_day": requests_per_day,
        "input_per_request": input_per_request,
        "output_per_request": output_per_request,
        "days": days,
        "daily_input_tokens": requests_per_day * input_per_request,
        "daily_output_tokens": requests_per_day * output_per_request,
        "monthly_input_tokens": requests_per_day * input_per_request * days,
        "monthly_output_tokens": requests_per_day * output_per_request * days,
        "daily_cost_usd": daily["total_cost_usd"],
        "monthly_cost_usd": round(daily["total_cost_usd"] * days, 6),
    }


def monthly_estimate_all(requests_per_day: float, input_per_request: float,
                         output_per_request: float, peak: bool = False,
                         days: int = 30,
                         prices: dict | None = None) -> list[dict]:
    prices = prices if prices is not None else load_prices()
    results = [monthly_estimate(m, requests_per_day, input_per_request,
                                output_per_request, peak, days, prices)
               for m in prices]
    return sorted(results, key=lambda r: r["monthly_cost_usd"])


def format_usd(value: float) -> str:
    """Format USD with sensible precision: $0.0450, $12.3400, $123.45."""
    if abs(value) >= 100:
        return f"${value:,.2f}"
    return f"${value:,.4f}"
