"""Command-line interface for api-bill."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import (PRICE_CHECKED_DATE, cheapest, estimate, estimate_all,
                   format_usd, load_prices, monthly_estimate,
                   monthly_estimate_all)

TEXT = {
    "zh": {
        "title": "AI API 费用估算",
        "checked": f"价格核对日期：{PRICE_CHECKED_DATE}，以官网为准（USD / 百万 token）",
        "peak": "高峰价", "offpeak": "非高峰价",
        "model": "模型", "input": "输入", "output": "输出", "total": "合计",
        "cheapest": "最便宜", "example": "示例价格，请自行核对",
        "tokens": "输入 {i:,} token，输出 {o:,} token",
        "monthly": "每天 {r:g} 次请求，每次输入 {i:,} / 输出 {o:,} token，按 30 天估算",
        "daily": "每天", "per_month": "每月（30 天）",
        "demo": "示例（--demo）：先按 token 估算，再按每天请求数估算月费",
        "need_tokens": "请提供 --input-tokens 和 --output-tokens，或用 --requests-per-day 估算月费，或先看 --demo。",
        "need_per_request": "用 --requests-per-day 时请同时提供 --input-per-request 和 --output-per-request。",
    },
    "en": {
        "title": "AI API cost estimate",
        "checked": f"Prices checked {PRICE_CHECKED_DATE}; official pricing prevails (USD per 1M tokens)",
        "peak": "peak", "offpeak": "off-peak",
        "model": "Model", "input": "Input", "output": "Output", "total": "Total",
        "cheapest": "cheapest", "example": "example price, verify it yourself",
        "tokens": "{i:,} input tokens, {o:,} output tokens",
        "monthly": "{r:g} requests/day, {i:,} input / {o:,} output tokens each, 30-day month",
        "daily": "per day", "per_month": "per month (30 days)",
        "demo": "Demo (--demo): token estimate first, then monthly estimate",
        "need_tokens": "Provide --input-tokens and --output-tokens, or --requests-per-day for a monthly estimate, or try --demo.",
        "need_per_request": "With --requests-per-day, also provide --input-per-request and --output-per-request.",
    },
}


def _label(r: dict, t: dict, best_model: str | None) -> str:
    name = r["model"]
    tags = []
    if best_model and name == best_model:
        tags.append(f"★ {t['cheapest']}")
    if r.get("example"):
        tags.append(t["example"])
    return name + (f" ({'; '.join(tags)})" if tags else "")


def render(results: list[dict], lang: str, fmt: str, mode: str,
           header: str) -> str:
    t = TEXT[lang]
    best = cheapest(results) if len(results) > 1 else None
    best_model = best["model"] if best else None
    if fmt == "json":
        return json.dumps({
            "price_checked_date": PRICE_CHECKED_DATE,
            "note": "Official pricing prevails / 以官网为准",
            "mode": mode,
            "cheapest": best_model,
            "results": results,
        }, ensure_ascii=False, indent=2)
    lines = [f"# {t['title']}" if fmt == "markdown" else t["title"],
             header, t["checked"], ""]
    if mode == "monthly":
        rows = [( _label(r, t, best_model), format_usd(r["daily_cost_usd"]),
                  format_usd(r["monthly_cost_usd"])) for r in results]
        cols = (t["model"], t["daily"], t["per_month"])
    else:
        rows = [(_label(r, t, best_model), format_usd(r["input_cost_usd"]),
                 format_usd(r["output_cost_usd"]),
                 format_usd(r["total_cost_usd"])) for r in results]
        cols = (t["model"], t["input"], t["output"], t["total"])
    if fmt == "markdown":
        lines.append("| " + " | ".join(cols) + " |")
        lines.append("|" + " --- |" * len(cols))
        lines += ["| " + " | ".join(row) + " |" for row in rows]
    else:
        name_w = max([len(r[0]) for r in rows] + [len(cols[0])])
        lines.append(cols[0].ljust(name_w) + "  " +
                     "  ".join(c.rjust(14) for c in cols[1:]))
        for row in rows:
            lines.append(row[0].ljust(name_w) + "  " +
                         "  ".join(c.rjust(14) for c in row[1:]))
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="api-bill",
        description="Estimate AI API costs (USD per 1M tokens). "
                    f"Prices checked {PRICE_CHECKED_DATE}; official pricing prevails.")
    p.add_argument("--input-tokens", type=int, help="input token count")
    p.add_argument("--output-tokens", type=int, help="output token count")
    p.add_argument("--model", help="only estimate this model (default: compare all)")
    p.add_argument("--peak", action="store_true", help="use peak-hour prices")
    p.add_argument("--lang", choices=("zh", "en"), default="en")
    p.add_argument("--format", choices=("text", "markdown", "json"), default="text")
    p.add_argument("--requests-per-day", type=float,
                   help="estimate monthly cost from requests per day (30 days)")
    p.add_argument("--input-per-request", type=int, help="input tokens per request")
    p.add_argument("--output-per-request", type=int, help="output tokens per request")
    p.add_argument("--prices", help="custom price table JSON file (merged over built-ins)")
    p.add_argument("--demo", action="store_true", help="show a worked example")
    p.add_argument("--version", action="version", version=f"api-bill {__version__}")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    t = TEXT[args.lang]
    try:
        prices = load_prices(args.prices)
        peak_word = t["peak"] if args.peak else t["offpeak"]
        if args.demo:
            print(t["demo"] + "\n")
            header = t["tokens"].format(i=100_000, o=50_000) + f" · {peak_word}"
            print(render(estimate_all(100_000, 50_000, args.peak, prices),
                         args.lang, args.format, "tokens", header))
            print()
            header = t["monthly"].format(r=100, i=2_000, o=1_000) + f" · {peak_word}"
            print(render(monthly_estimate_all(100, 2_000, 1_000, args.peak,
                                              prices=prices),
                         args.lang, args.format, "monthly", header))
            return 0
        if args.requests_per_day is not None:
            if args.input_per_request is None or args.output_per_request is None:
                print(t["need_per_request"], file=sys.stderr)
                return 2
            header = (t["monthly"].format(r=args.requests_per_day,
                                          i=args.input_per_request,
                                          o=args.output_per_request)
                      + f" · {peak_word}")
            if args.model:
                results = [monthly_estimate(args.model, args.requests_per_day,
                                            args.input_per_request,
                                            args.output_per_request,
                                            args.peak, prices=prices)]
            else:
                results = monthly_estimate_all(args.requests_per_day,
                                               args.input_per_request,
                                               args.output_per_request,
                                               args.peak, prices=prices)
            print(render(results, args.lang, args.format, "monthly", header))
            return 0
        if args.input_tokens is None or args.output_tokens is None:
            print(t["need_tokens"], file=sys.stderr)
            return 2
        header = (t["tokens"].format(i=args.input_tokens, o=args.output_tokens)
                  + f" · {peak_word}")
        if args.model:
            results = [estimate(args.model, args.input_tokens,
                                args.output_tokens, args.peak, prices)]
        else:
            results = estimate_all(args.input_tokens, args.output_tokens,
                                   args.peak, prices)
        print(render(results, args.lang, args.format, "tokens", header))
        return 0
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(f"api-bill: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
