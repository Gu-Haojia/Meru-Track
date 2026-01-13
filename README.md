# Mercari 关键词监视脚本

使用官方接口按“新着顺序”轮询指定关键词，一旦出现新商品即本地通知。

## 快速开始
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 单次查询（查询功能）：打印当前最新列表
python monitor.py --keyword "iphone" --print-initial

# 持续监控（新品通知）：默认首轮仅初始化（不打印列表），之后只有新品才打印
python monitor.py --keyword "switch" --interval 60 --watch

# 查询 + 新品通知（先查看首轮列表，再监控新品）
# 方式一：先跑查询，再跑监控
python monitor.py --keyword "switch" --print-initial
python monitor.py --keyword "switch" --interval 60 --watch
# 方式二：不需要监控时也可直接查询一次
python monitor.py --keyword "switch" --print-initial

# 价格过滤示例（¥5000 以上，¥20000 以下，注意为本地过滤）
python monitor.py --keyword "iphone" --watch --price-min 5000 --price-max 20000
```

## 选项
- `--keyword/-k`：可以重复传入多个关键词。
- `--interval/-i`：轮询间隔，默认 60 秒。
- `--limit`：每轮最多打印的条数，默认 5。
- `--include-sold`：包含已售/交易中的商品（默认仅销售中）。
- `--watch`：持续监控，首轮只初始化并提示，之后仅打印新品；不加则只查询一次。
- `--print-initial`：仅用于查询模式；如果已加 `--watch`，首轮不会打印列表。
- `--price-min` / `--price-max`：价格下限/上限（JPY，0 表示不限制）。过滤发生在抓取结果后进行本地筛选，非接口参数。

通知使用 macOS 的 `osascript`，如果不可用则仅在终端输出。退出请直接 `Ctrl+C`。
