# Changelog

## 0.1.0 — 2026-12-15

- First release.
- Estimate AI API costs by input/output tokens, comparing all models and
  marking the cheapest (★), or a single model with `--model`.
- Monthly estimate from requests per day (`--requests-per-day`,
  `--input-per-request`, `--output-per-request`, 30-day month).
- Peak / off-peak prices (`--peak`).
- Built-in prices (USD per 1M tokens, checked 2026-12-15, official
  pricing prevails): deepseek-flash and deepseek-v4-pro, plus editable
  `example-cheap` / `example-pro` placeholder entries.
- Custom price table via `--prices` JSON, merged over the built-ins.
- Chinese/English output (`--lang zh|en`) in text, Markdown, or JSON.
- Phone-friendly web calculator in `docs/index.html` with an editable
  price table.
- Pure Python standard library, zero dependencies, Python ≥ 3.10.
