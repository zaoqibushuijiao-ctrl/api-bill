# api-bill 中文教程

api-bill 用来估算 AI API 要花多少钱：可以按 token 数算一次的费用，
也可以按「每天多少次请求」估算一个月的费用。价格分高峰/非高峰，
单位是 USD / 百万 token。

> ⚠️ 内置价格核对日期：**2026-12-15**。价格随时可能调整，**以官网为准**。
> `example-cheap`、`example-pro` 是示例条目，不是任何厂商的现价，请自行核对后替换。

## 1. 网页版用法（最简单，手机就能用）

打开网页版：https://zaoqibushuijiao-ctrl.github.io/api-bill/

1. 在「按 token 估算」里填输入 token 数和输出 token 数；
2. 如果是高峰时段用，勾选「高峰价」；
3. 结果表会列出全部模型并标出最便宜的；
4. 想估算月费，就在「按每天请求数估算月费」里填每天请求数、
   每次请求的输入/输出 token（按 30 天算）；
5. 价格表里的数字可以直接改——官网调价了、或想换成别的模型，
   把输入框里的价格改掉，结果立刻重新计算。

网页版是纯前端计算，不联网、不上传你的数据。

## 2. 安装命令行版

需要 Python ≥ 3.10，零依赖。下载/克隆项目后，在项目目录里：

```bash
# 不安装，直接跑
python3 -m api_bill --demo --lang zh

# 或安装成 api-bill 命令
pip install .
api-bill --demo --lang zh
```

先跑一次 `--demo` 看示例输出，确认能用。

## 3. 按 token 估算

```bash
# 全部模型对比，★ 是最便宜的
api-bill --input-tokens 100000 --output-tokens 50000 --lang zh

# 只看一个模型
api-bill --input-tokens 100000 --output-tokens 50000 --model deepseek-flash --lang zh

# 输出 Markdown 表格（方便贴到笔记/文档里）
api-bill --input-tokens 100000 --output-tokens 50000 --lang zh --format markdown

# 输出 JSON（方便脚本处理）
api-bill --input-tokens 100000 --output-tokens 50000 --format json
```

计算公式很简单：费用 = 输入 token ÷ 100 万 × 输入单价 + 输出 token ÷ 100 万 × 输出单价。
例如 deepseek-flash 非高峰：10 万输入 + 5 万输出
= 0.1 × $0.15 + 0.05 × $0.60 = $0.0450。

token 怎么估？粗略地，中文约 1 个字 ≈ 1～1.5 token，英文约 4 个字符 ≈ 1 token；
准确数字请看各厂商的 tokenizer 或账单明细。

## 4. 按每天请求数估算月费

```bash
api-bill --requests-per-day 100 --input-per-request 2000 --output-per-request 1000 --lang zh
```

意思是：每天 100 次请求，每次输入 2000 token、输出 1000 token。
输出会给出每天费用和每月费用（一个月按 30 天算）。
同样可以加 `--model` 只看一个模型，或 `--peak` 按高峰价算。

## 5. 高峰 / 非高峰

部分厂商在高峰时段收费更高。内置表里 DeepSeek 两个模型的高峰价是非高峰的 2 倍：

| 模型 | 输入（非高峰） | 输出（非高峰） | 输入（高峰） | 输出（高峰） |
| --- | ---: | ---: | ---: | ---: |
| deepseek-flash | 0.15 | 0.60 | 0.30 | 1.20 |
| deepseek-v4-pro | 0.66 | 1.98 | 1.32 | 3.96 |

（USD / 百万 token，核对日期 2026-12-15，以官网为准；高峰时段的定义也以官网为准。）

加 `--peak` 就按高峰价算，不加就是非高峰价。
如果你的用量一半在高峰、一半不在，分别算两次再相加即可。

## 6. 自定义价格表（--prices）

官网调价了，或者想加入别的模型，写一个 JSON 文件用 `--prices` 传入。
它会**合并**到内置表上：同名模型覆盖内置价格，新名字新增模型，
没提到的内置模型保留。

格式（USD / 百万 token）：

```json
{
  "my-model": {
    "input": 0.5,
    "output": 1.5,
    "peak_input": 1.0,
    "peak_output": 3.0
  },
  "deepseek-flash": {
    "input": 0.15,
    "output": 0.60,
    "peak_input": 0.30,
    "peak_output": 1.20
  }
}
```

字段说明：

- `input` / `output`：非高峰输入/输出单价，必填；
- `peak_input` / `peak_output`：高峰单价，可省略（省略时等于非高峰价）；
- 也可以用 `{"models": { ... }}` 包一层，效果一样。

用法：

```bash
api-bill --input-tokens 100000 --output-tokens 50000 --prices prices.json --lang zh
```

## 7. 常见问题

**Q：价格准吗？**
A：内置价格核对日期是 2026-12-15，之后厂商可能调价。以官网为准；
发现对不上，用 `--prices` 覆盖，或在网页版里改价格框。

**Q：example-cheap / example-pro 是什么？**
A：可编辑的示例条目，方便你对照「便宜档/贵档」大概差多少，
不是任何厂商的价格。正式估算前请替换成你核对过的真实价格。

**Q：为什么最便宜的标了 ★，但它是示例模型？**
A：对比包含示例条目。如果你只想比真实模型，用 `--prices` 把示例条目
改成真实价格，或用 `--model` 指定模型单独看。

**Q：缓存命中、批量折扣、免费额度算吗？**
A：不算。api-bill 只按输入/输出 token × 单价估算，
缓存和折扣请按官网规则另行调整（可以把单价改成折后价再算）。

**Q：金额为什么是美元？**
A：内置价格是 USD。需要人民币的话，按当天汇率乘一下即可。

**Q：月费为什么按 30 天？**
A：统一口径方便对比。想算 31 天，把月费 ÷ 30 × 31 即可。

**Q：报错 unknown model 怎么办？**
A：模型名拼错了，或不在价格表里。报错信息会列出已知模型名；
新模型请先用 `--prices` 加进价格表。
