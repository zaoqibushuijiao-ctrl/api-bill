# api-bill（中文说明）

估算 AI API 费用：按 token 算，或按每天请求数估算月费，区分高峰/非高峰价。
纯 Python 标准库、零依赖、Python ≥ 3.10，中英文输出，支持
text / markdown / json 三种格式。

- 🌐 **网页版（手机友好）：** https://zaoqibushuijiao-ctrl.github.io/api-bill/
- 📖 **详细中文教程：** [TUTORIAL.zh-CN.md](TUTORIAL.zh-CN.md)
- 🇬🇧 **English README:** [README.md](README.md)

## 内置价格表

单位：USD / 百万 token。**核对日期 2026-12-15，以官网为准**——价格会变，
正式估算前请去官网核对。

| 模型 | 输入（非高峰） | 输出（非高峰） | 输入（高峰） | 输出（高峰） |
| --- | ---: | ---: | ---: | ---: |
| deepseek-flash | 0.15 | 0.60 | 0.30 | 1.20 |
| deepseek-v4-pro | 0.66 | 1.98 | 1.32 | 3.96 |
| example-cheap | 0.10 | 0.40 | 0.10 | 0.40 |
| example-pro | 1.00 | 4.00 | 1.00 | 4.00 |

`example-cheap`、`example-pro` 是**可编辑的示例条目，不是任何厂商的价格**，
请自行核对后替换（见下文 `--prices`，或在网页版里直接改价格框）。

## 快速开始

在项目目录里不用安装就能跑：

```bash
python3 -m api_bill --demo --lang zh
python3 -m api_bill --input-tokens 100000 --output-tokens 50000 --lang zh
python3 -m api_bill --input-tokens 100000 --output-tokens 50000 --peak --lang zh
python3 -m api_bill --input-tokens 100000 --output-tokens 50000 --model deepseek-flash --lang zh
```

也可以 `pip install .` 后用 `api-bill` 命令。

不指定 `--model` 时会列出全部模型对比，并用 ★ 标出最便宜的。

## 按每天请求数估算月费

```bash
api-bill --requests-per-day 100 --input-per-request 2000 --output-per-request 1000 --lang zh
```

按 30 天算一个月，同时给出每天和每月的费用。

## 自定义价格表

`--prices prices.json` 把你的价格表合并到内置表上（同名覆盖、新名新增）。
单位 USD / 百万 token，高峰价可省略（默认等于非高峰价）：

```json
{
  "my-model": {"input": 0.5, "output": 1.5, "peak_input": 1.0, "peak_output": 3.0}
}
```

更多细节见 [TUTORIAL.zh-CN.md](TUTORIAL.zh-CN.md)，
示例报告见 [examples/sample-report.md](examples/sample-report.md)。

## 测试

```bash
python3 -m unittest discover -s tests -v
```

## 许可证

MIT © 2026 pei，见 [LICENSE](LICENSE)。
