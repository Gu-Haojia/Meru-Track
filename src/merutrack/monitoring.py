from __future__ import annotations

import sys
import time
from typing import Any, Dict, Iterable, List, Optional, Protocol, Set, TextIO

from .client import DPoPClient
from .formatting import format_item, item_url


class SearchClient(Protocol):
    def search(
        self,
        keyword: str,
        status_on_sale_only: bool = True,
        page_size: int = 40,
    ) -> Dict[str, Any]:
        ...


def item_within_price(item: Dict[str, Any], price_min: int, price_max: int) -> bool:
    try:
        price = int(item.get("price") or 0)
    except (TypeError, ValueError):
        return False
    if price_min and price < price_min:
        return False
    if price_max and price > price_max:
        return False
    return True


def filter_items(
    items: Iterable[Dict[str, Any]],
    price_min: int,
    price_max: int,
) -> List[Dict[str, Any]]:
    return [item for item in items if item_within_price(item, price_min, price_max)]


def monitor(
    keywords: List[str],
    interval: float,
    limit_per_cycle: int,
    include_sold: bool,
    watch: bool,
    print_initial: bool,
    price_min: int,
    price_max: int,
    client: Optional[SearchClient] = None,
    output: TextIO = sys.stdout,
    error_output: TextIO = sys.stderr,
) -> None:
    search_client = client or DPoPClient()
    seen: Dict[str, Set[str]] = {keyword: set() for keyword in keywords}
    first_cycle = True

    while True:
        try:
            for keyword in keywords:
                data = search_client.search(
                    keyword,
                    status_on_sale_only=not include_sold,
                )
                items = filter_items(data.get("items", []), price_min, price_max)

                if first_cycle and watch:
                    seen[keyword].update(
                        item.get("id") for item in items if item.get("id")
                    )
                    continue

                if first_cycle and print_initial and not watch:
                    print_items(keyword, items[:limit_per_cycle], seen[keyword], output)
                    continue

                new_items = [item for item in items if item.get("id") not in seen[keyword]]
                if new_items:
                    print_items(
                        keyword,
                        new_items[:limit_per_cycle],
                        seen[keyword],
                        output,
                        prefix="[NEW]",
                    )
                else:
                    print(f"[{keyword}] 无新品", file=output)

                seen[keyword].update(item.get("id") for item in items if item.get("id"))

            if first_cycle and watch:
                print("首轮初始化完成，开始监控新品", file=output)
        except KeyboardInterrupt:
            print("Interrupted, exiting.", file=output)
            return
        except Exception as exc:  # noqa: BLE001
            print(f"Error during poll: {exc}", file=error_output)

        if not watch:
            break
        first_cycle = False
        time.sleep(interval)


def print_items(
    keyword: str,
    items: Iterable[Dict[str, Any]],
    seen: Set[str],
    output: TextIO,
    prefix: str = "",
) -> None:
    for item in items:
        item_id = item.get("id")
        if item_id:
            seen.add(str(item_id))
        summary = format_item(item)
        link = item_url(str(item_id)) if item_id else ""
        label = f"{prefix}[{keyword}]" if prefix else f"[{keyword}]"
        print(f"{label} {summary} {link}", file=output)
