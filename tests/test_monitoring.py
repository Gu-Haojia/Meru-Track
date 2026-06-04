from __future__ import annotations

import io
from typing import Any, Dict, List

from merutrack.monitoring import filter_items, monitor


class FakeClient:
    def __init__(self, items: List[Dict[str, Any]]) -> None:
        self.items = items
        self.calls: List[tuple[str, bool]] = []

    def search(
        self,
        keyword: str,
        status_on_sale_only: bool = True,
        page_size: int = 40,
    ) -> Dict[str, Any]:
        self.calls.append((keyword, status_on_sale_only))
        return {"items": self.items}


def test_filter_items_applies_price_bounds() -> None:
    items = [
        {"id": "1", "price": 1000},
        {"id": "2", "price": 5000},
        {"id": "3", "price": 9000},
    ]

    filtered = filter_items(items, price_min=2000, price_max=7000)

    assert [item["id"] for item in filtered] == ["2"]


def test_monitor_query_mode_prints_initial_items() -> None:
    output = io.StringIO()
    client = FakeClient(
        [
            {"id": "m1", "name": "Switch OLED", "price": 28000},
            {"id": "m2", "name": "Switch Lite", "price": 12000},
        ]
    )

    monitor(
        keywords=["switch"],
        interval=0,
        limit_per_cycle=1,
        include_sold=False,
        watch=False,
        print_initial=True,
        price_min=0,
        price_max=0,
        client=client,
        output=output,
    )

    assert client.calls == [("switch", True)]
    assert "[switch] Switch OLED | ¥28000 |" in output.getvalue()
    assert "https://jp.mercari.com/item/m1" in output.getvalue()
