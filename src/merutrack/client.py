from __future__ import annotations

import base64
import time
import uuid
import warnings
from typing import Any, Dict

warnings.filterwarnings(
    "ignore",
    message="urllib3 v2 only supports OpenSSL",
    category=Warning,
)

import jwt
import requests
from cryptography.hazmat.primitives.asymmetric import ec

API_URL = "https://api.mercari.jp/v2/entities:search"


def b64url_int(value: int) -> str:
    width = (value.bit_length() + 7) // 8
    raw = value.to_bytes(width, "big")
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


class DPoPClient:
    def __init__(self) -> None:
        self._key = ec.generate_private_key(ec.SECP256R1())

    def _build_dpop(self, method: str, url: str) -> str:
        public_numbers = self._key.public_key().public_numbers()
        jwk = {
            "kty": "EC",
            "crv": "P-256",
            "x": b64url_int(public_numbers.x),
            "y": b64url_int(public_numbers.y),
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
    ) -> Dict[str, Any]:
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
            "User-Agent": "MeruTrack/1.0 (+https://jp.mercari.com)",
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
