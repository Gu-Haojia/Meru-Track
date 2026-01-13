#!/usr/bin/env python3
"""
Mercari keyword watcher: polls newest items and notifies when fresh listings appear.
"""

import argparse
import base64
import json
import sys
import time
import uuid
import warnings
from datetime import datetime, timezone
from typing import Dict, Iterable, List, Optional, Set

# Silence noisy LibreSSL warning on macOS system Python.
warnings.filterwarnings(
    "ignore",
    message="urllib3 v2 only supports OpenSSL",
    category=Warning,
)

import jwt
import requests
from cryptography.hazmat.primitives.asymmetric import ec

API_URL = "https://api.mercari.jp/v2/entities:search"
ITEM_URL = "https://jp.mercari.com/item/{id}"


def _b64url_int(value: int) -> str:
    """Return URL-safe base64 encoding of an int without padding."""
    width = (value.bit_length() + 7) // 8
    raw = value.to_bytes(width, "big")
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


class DPoPClient:
    """Minimal client able to call Mercari search API using DPoP proof."""

    def __init__(self) -> None:
        self._key = ec.generate_private_key(ec.SECP256R1())

    def _build_dpop(self, method: str, url: str) -> str:
        public_numbers = self._key.public_key().public_numbers()
        jwk = {
            "kty": "EC",
            "crv": "P-256",
            "x": _b64url_int(public_numbers.x),
            "y": _b64url_int(public_numbers.y),
        }
        headers = {"typ": "dpop+jwt", "alg": "ES256", "jwk": jwk}
        payload = {
            "htu": url,
            "htm": method,
            "iat": int(time.time()),
            "jti": str(uuid.uuid4()),
        }
        return jwt.encode(payload, self._key, algorithm="ES256", headers=headers)

    def search(
        self,
        keyword: str,
        status_on_sale_only: bool = True,
        page_size: int = 40,
    ) -> Dict:
        """Call Mercari search API for a keyword."""
        dpop = self._build_dpop("POST", API_URL)
        statuses = ["STATUS_ON_SALE"] if status_on_sale_only else []
        body = {
            "userId": "",
            "pageSize": page_size,
            "pageToken": "",
            "searchSessionId": uuid.uuid4().hex,
            "source": "BaseSerp",
            "indexRouting": "INDEX_ROUTING_UNSPECIFIED",
            "thumbnailTypes": [],
            "searchCondition": {
                "keyword": keyword,
                "excludeKeyword": "",
                "sort": "SORT_CREATED_TIME",
                "order": "ORDER_DESC",
                "status": statuses,
                "sizeId": [],
                "categoryId": [],
                "brandId": [],
                "sellerId": [],
                "priceMin": 0,
                "priceMax": 0,
                "itemConditionId": [],
                "shippingPayerId": [],
                "shippingFromArea": [],
                "shippingMethod": [],
                "colorId": [],
                "hasCoupon": False,
                "createdAfterDate": None,
                "createdBeforeDate": None,
                "attributes": [],
                "itemTypes": [],
                "skuIds": [],
                "shopIds": [],
                "excludeShippingMethodIds": [],
            },
            "serviceFrom": "web-suruga-ssr",
            "withItemBrand": True,
            "withItemSize": False,
            "withItemPromotions": True,
            "withItemSizes": True,
            "withShopname": False,
            "useDynamicAttribute": True,
            "withSuggestedItems": True,
            "withOfferPricePromotion": True,
            "withProductSuggest": True,
            "withParentProducts": False,
            "withProductArticles": True,
            "withSearchConditionId": False,
            "withAuction": True,
            "laplaceDeviceUuid": "",
        }
        headers = {
            "User-Agent": "MercariWatcher/1.0 (+https://jp.mercari.com)",
            "Content-Type": "application/json",
            "X-Platform": "web",
            "X-Country-Code": "JP",
            "DPoP": dpop,
            "Accept-Language": "ja",
            "Accept": "application/json, text/plain, */*",
            "Referer": "https://jp.mercari.com/",
        }
        response = requests.post(API_URL, json=body, headers=headers, timeout=20)
        response.raise_for_status()
        return response.json()


def format_item(item: Dict) -> str:
    price = item.get("price") or "?"
    created = item.get("created")
    created_at = ""
    if created:
        try:
            ts = int(created)
            created_at = datetime.fromtimestamp(ts, tz=timezone.utc).astimezone().strftime(
                "%m-%d %H:%M"
            )
        except Exception:
            created_at = ""
    return f"{item.get('name','')} | ¥{price} | {created_at}"


def monitor(
    keywords: List[str],
    interval: float,
    limit_per_cycle: int,
    include_sold: bool,
    watch: bool,
    print_initial: bool,
    price_min: int,
    price_max: int,
) -> None:
    client = DPoPClient()
    seen: Dict[str, Set[str]] = {kw: set() for kw in keywords}
    first_cycle = True
    while True:
        try:
            for kw in keywords:
                data = client.search(
                    kw,
                    status_on_sale_only=not include_sold,
                )
                items = data.get("items", [])

                def within_price(item: Dict) -> bool:
                    try:
                        price = int(item.get("price") or 0)
                    except Exception:
                        return False
                    if price_min and price < price_min:
                        return False
                    if price_max and price > price_max:
                        return False
                    return True

                filtered_items = [it for it in items if within_price(it)]

                # watch 模式首轮仅初始化，不输出列表
                if first_cycle and watch:
                    seen[kw].update(item.get("id") for item in filtered_items if item.get("id"))
                    continue

                # Query mode: 首轮可以打印当前列表（仅非 watch）
                if first_cycle and print_initial and not watch:
                    for item in filtered_items[:limit_per_cycle]:
                        item_id = item.get("id")
                        if item_id:
                            seen[kw].add(item_id)
                        summary = format_item(item)
                        link = ITEM_URL.format(id=item_id) if item_id else ""
                        print(f"[{kw}] {summary} {link}")
                    continue

                new_items = [item for item in filtered_items if item.get("id") not in seen[kw]]

                # 新品通知：仅打印新出现的
                if new_items:
                    for item in new_items[:limit_per_cycle]:
                        item_id = item.get("id")
                        if item_id:
                            seen[kw].add(item_id)
                        summary = format_item(item)
                        link = ITEM_URL.format(id=item_id) if item_id else ""
                        print(f"[NEW][{kw}] {summary} {link}")
                else:
                    print(f"[{kw}] 无新品")

                # keep seen small by trimming to current page
                seen[kw].update(item.get("id") for item in filtered_items if item.get("id"))

            if first_cycle and watch:
                print("首轮初始化完成，开始监控新品")
        except KeyboardInterrupt:
            print("Interrupted, exiting.")
            return
        except Exception as exc:  # noqa: BLE001
            print(f"Error during poll: {exc}", file=sys.stderr)

        if not watch:
            break
        first_cycle = False
        time.sleep(interval)


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Monitor Mercari for new keyword matches.")
    parser.add_argument("--keyword", "-k", action="append", required=True, help="Keyword to watch")
    parser.add_argument("--interval", "-i", type=float, default=60.0, help="Polling interval in seconds")
    parser.add_argument("--limit", type=int, default=5, help="Max notifications per cycle per keyword")
    parser.add_argument("--include-sold", action="store_true", help="Include sold/trading items")
    parser.add_argument("--price-min", type=int, default=0, help="Minimum price in JPY (default 0)")
    parser.add_argument("--price-max", type=int, default=0, help="Maximum price in JPY (0 means no cap)")
    parser.add_argument(
        "--watch",
        action="store_true",
        help="持续监控，仅打印出现的新品；不加时只查询一次",
    )
    parser.add_argument(
        "--print-initial",
        action="store_true",
        help="在首轮打印当前列表（查询功能），后续仅新品",
    )
    return parser.parse_args(argv)


if __name__ == "__main__":
    args = parse_args()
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
