<p align="center">
  <h1 align="center">MeruTrack</h1>
  <p align="center">一个轻量的 Mercari 关键词监控 CLI，用于追踪新着商品并打印新品通知。</p>
</p>

<p align="center">
  <img alt="Python 3.9+" src="https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white">
  <img alt="Version 1.0" src="https://img.shields.io/badge/version-1.0-blue">
  <img alt="License MIT" src="https://img.shields.io/badge/license-MIT-blue">
  <img alt="CLI" src="https://img.shields.io/badge/interface-CLI-111827">
</p>

## 概览

MeruTrack 会按新着顺序查询 Mercari 关键词结果，并在持续监控模式下只打印新出现的商品。它适合用于二手商品蹲守、价格区间筛选和自动化监控工作流。

项目现在采用标准 Python 包结构，既支持安装后的 `merutrack` 命令，也保留根目录 `python monitor.py ...` 的兼容入口。

## 特性

- 多关键词监控：`--keyword` 可以重复传入。
- 新着顺序查询：默认只关注最新商品列表。
- 新品通知模式：首轮初始化，后续仅输出新出现的商品。
- 本地价格过滤：支持最低价和最高价筛选。
- 可测试结构：网络请求、输出格式、监控循环拆分为独立模块。
- 开源项目元数据：包含 `pyproject.toml`、MIT License、贡献指南和单元测试。

## 安装

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

只安装运行依赖：

```bash
python -m pip install -r requirements.txt
python -m pip install -e .
```

## 使用方法

### 单次查询

打印当前关键词的新着结果：

```bash
merutrack --keyword "iphone" --print-initial
```

兼容旧入口：

```bash
python monitor.py --keyword "iphone" --print-initial
```

### 持续监控

首轮只初始化，不打印已有列表；之后发现新品才输出：

```bash
merutrack --keyword "switch" --interval 60 --watch
```

### 多关键词

```bash
merutrack \
  --keyword "switch" \
  --keyword "iphone" \
  --interval 90 \
  --watch
```

### 价格过滤

价格过滤在抓取结果后本地执行：

```bash
merutrack \
  --keyword "iphone" \
  --price-min 5000 \
  --price-max 20000 \
  --watch
```

### 包含已售商品

默认只看销售中的商品。需要包含已售或交易中的商品时：

```bash
merutrack --keyword "camera" --include-sold --print-initial
```

## 参数

| 参数 | 说明 |
| --- | --- |
| `--keyword`, `-k` | 关键词，可重复传入多个。 |
| `--interval`, `-i` | 轮询间隔，默认 `60` 秒。 |
| `--limit` | 每轮每个关键词最多输出条数，默认 `5`。 |
| `--include-sold` | 包含已售或交易中的商品。 |
| `--price-min` | 最低价格，单位 JPY，`0` 表示不限制。 |
| `--price-max` | 最高价格，单位 JPY，`0` 表示不限制。 |
| `--watch` | 持续监控模式。 |
| `--print-initial` | 单次查询时打印首轮列表。 |

## 项目结构

```text
src/merutrack/
  client.py       Mercari 搜索请求与 DPoP proof
  cli.py          命令行参数与入口
  formatting.py   商品摘要与链接格式化
  monitoring.py   监控循环、价格过滤与输出
  __init__.py     版本信息
monitor.py        兼容旧用法的根目录入口
tests/            单元测试
```

## 开发

```bash
python -m pip install -e ".[dev]"
.venv/bin/python -m pytest -q
```

测试不会访问 Mercari 真实接口；监控逻辑通过 fake client 验证。

## 注意事项

- 请合理设置 `--interval`，避免过高频率请求。
- Mercari 接口行为可能变化；如果查询失败，优先检查网络、请求头和接口响应格式。
- 本工具只负责打印终端通知，不会自动下单或修改商品状态。

## 许可证

本项目使用 MIT License。详见 [LICENSE](LICENSE)。
