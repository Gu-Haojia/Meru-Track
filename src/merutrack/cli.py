from __future__ import annotations

import argparse
from typing import Iterable, Optional

from .monitoring import monitor


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="merutrack",
        description="Monitor Mercari for new keyword matches.",
    )
    parser.add_argument(
        "--keyword",
        "-k",
        action="append",
        required=True,
        help="Keyword to watch. Can be passed multiple times.",
    )
    parser.add_argument(
        "--interval",
        "-i",
        type=float,
        default=60.0,
        help="Polling interval in seconds.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=5,
        help="Max notifications per cycle per keyword.",
    )
    parser.add_argument(
        "--include-sold",
        action="store_true",
        help="Include sold and trading items.",
    )
    parser.add_argument(
        "--price-min",
        type=int,
        default=0,
        help="Minimum price in JPY. 0 means no minimum.",
    )
    parser.add_argument(
        "--price-max",
        type=int,
        default=0,
        help="Maximum price in JPY. 0 means no cap.",
    )
    parser.add_argument(
        "--watch",
        action="store_true",
        help="持续监控，仅打印出现的新品；不加时只查询一次。",
    )
    parser.add_argument(
        "--print-initial",
        action="store_true",
        help="在首轮打印当前列表；watch 模式下首轮仍只初始化。",
    )
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    monitor(
        keywords=args.keyword,
        interval=args.interval,
        limit_per_cycle=args.limit,
        include_sold=args.include_sold,
        watch=args.watch,
        print_initial=args.print_initial,
        price_min=args.price_min,
        price_max=args.price_max,
    )
    return 0
