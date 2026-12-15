# Contributing

Thanks for helping improve api-bill!

## Ground rules

- **Zero dependencies.** Pure Python standard library only, Python ≥ 3.10.
- **No invented prices.** Only add or update a built-in price if you checked
  it on the provider's official pricing page; note the check date in your
  PR. Placeholder entries must stay clearly labelled as examples.
- Keep output available in both Chinese and English (`--lang zh|en`).

## Development

```bash
python3 -m unittest discover -s tests -v
python3 -m api_bill --demo --lang zh
```

Add a test in `tests/test_core.py` for any behaviour change (unittest style).

## Pull requests

- Keep changes small and focused.
- Update `README.md`, `README.zh-CN.md`, and `TUTORIAL.zh-CN.md` when
  user-facing behaviour changes.
- If you change built-in prices, also update the price table in
  `docs/index.html` and the check date everywhere it appears.
