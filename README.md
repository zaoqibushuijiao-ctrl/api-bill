# api-bill

Estimate AI API costs — by tokens, or by requests per day — with peak and
off-peak prices. Pure Python standard library, zero dependencies,
Python ≥ 3.10. Output in English or Chinese, as text, Markdown, or JSON.

- 🌐 **Web version (phone-friendly):** https://zaoqibushuijiao-ctrl.github.io/api-bill/
- 📖 **中文教程 (Chinese tutorial):** [TUTORIAL.zh-CN.md](TUTORIAL.zh-CN.md)
- 🇨🇳 **中文说明：** [README.zh-CN.md](README.zh-CN.md)

## Built-in prices

USD per 1,000,000 tokens. **Checked 2026-12-15; the provider's official
pricing page prevails** — prices change, so verify before you rely on an
estimate.

| Model | Input (off-peak) | Output (off-peak) | Input (peak) | Output (peak) |
| --- | ---: | ---: | ---: | ---: |
| deepseek-flash | 0.15 | 0.60 | 0.30 | 1.20 |
| deepseek-v4-pro | 0.66 | 1.98 | 1.32 | 3.96 |
| example-cheap | 0.10 | 0.40 | 0.10 | 0.40 |
| example-pro | 1.00 | 4.00 | 1.00 | 4.00 |

`example-cheap` and `example-pro` are **editable example entries, not any
vendor's prices** — replace them with prices you verified yourself (see
`--prices` below, or edit the table in the web version).

## Quick start

No install needed from a checkout:

```bash
python3 -m api_bill --demo --lang zh
python3 -m api_bill --input-tokens 100000 --output-tokens 50000
python3 -m api_bill --input-tokens 100000 --output-tokens 50000 --peak --lang zh
python3 -m api_bill --input-tokens 100000 --output-tokens 50000 --model deepseek-flash
```

Or install it (`pip install .`) and use the `api-bill` command.

Without `--model`, all models are compared and the cheapest is marked ★.

## Monthly estimate

Estimate a monthly bill from requests per day (a month = 30 days):

```bash
api-bill --requests-per-day 100 --input-per-request 2000 --output-per-request 1000 --lang zh
```

## Custom prices

`--prices prices.json` merges your table over the built-ins (same name
overrides, new names are added). USD per 1M tokens; peak prices are
optional and default to the off-peak price:

```json
{
  "my-model": {"input": 0.5, "output": 1.5, "peak_input": 1.0, "peak_output": 3.0},
  "deepseek-flash": {"input": 0.15, "output": 0.60, "peak_input": 0.30, "peak_output": 1.20}
}
```

## Options

| Option | Meaning |
| --- | --- |
| `--input-tokens N` / `--output-tokens M` | token counts to price |
| `--model NAME` | only this model (default: compare all, mark cheapest) |
| `--peak` | use peak-hour prices |
| `--requests-per-day R` | monthly estimate mode (30 days) |
| `--input-per-request N` / `--output-per-request M` | tokens per request |
| `--prices FILE` | custom price table JSON, merged over built-ins |
| `--lang zh\|en` | output language (default `en`) |
| `--format text\|markdown\|json` | output format (default `text`) |
| `--demo` | worked example |

See [examples/sample-report.md](examples/sample-report.md) for a sample report.

## Development

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT © 2026 pei. See [LICENSE](LICENSE).
