from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict

ITEM_URL = "https://jp.mercari.com/item/{id}"


def item_url(item_id: str) -> str:
    return ITEM_URL.format(id=item_id)


def format_item(item: Dict[str, Any]) -> str:
    price = item.get("price") or "?"
    created = item.get("created")
    created_at = ""
    if created:
        try:
            ts = int(created)
            created_at = datetime.fromtimestamp(ts, tz=timezone.utc).astimezone().strftime(
                "%m-%d %H:%M"
            )
        except (TypeError, ValueError, OSError):
            created_at = ""
    return f"{item.get('name', '')} | ¥{price} | {created_at}"
