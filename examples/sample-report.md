# Sample report / 示例估算报告

Numbers match `api-bill --demo --lang zh --format markdown`
(prices checked 2026-12-15; official pricing prevails / 以官网为准).

## 按 token 估算

输入 100,000 token，输出 50,000 token · 非高峰价

| 模型 | 输入 | 输出 | 合计 |
| --- | --- | --- | --- |
| example-cheap (★ 最便宜; 示例价格，请自行核对) | $0.0100 | $0.0200 | $0.0300 |
| deepseek-flash | $0.0150 | $0.0300 | $0.0450 |
| deepseek-v4-pro | $0.0660 | $0.0990 | $0.1650 |
| example-pro (示例价格，请自行核对) | $0.1000 | $0.2000 | $0.3000 |

## 按每天请求数估算月费

每天 100 次请求，每次输入 2,000 / 输出 1,000 token，按 30 天估算 · 非高峰价

| 模型 | 每天 | 每月（30 天） |
| --- | --- | --- |
| example-cheap (★ 最便宜; 示例价格，请自行核对) | $0.0600 | $1.8000 |
| deepseek-flash | $0.0900 | $2.7000 |
| deepseek-v4-pro | $0.3300 | $9.9000 |
| example-pro (示例价格，请自行核对) | $0.6000 | $18.0000 |

> `example-cheap` / `example-pro` 是示例价格，请自行核对；
> 真实价格以官网为准（核对日期 2026-12-15）。
