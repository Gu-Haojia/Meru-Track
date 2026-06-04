from merutrack.formatting import format_item, item_url


def test_format_item_handles_missing_created_time() -> None:
    assert format_item({"name": "Nintendo Switch", "price": 18000}) == (
        "Nintendo Switch | ¥18000 | "
    )


def test_item_url_uses_mercari_item_page() -> None:
    assert item_url("m123") == "https://jp.mercari.com/item/m123"
