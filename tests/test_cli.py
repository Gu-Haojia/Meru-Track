from merutrack.cli import parse_args


def test_parse_args_accepts_multiple_keywords() -> None:
    args = parse_args(["-k", "switch", "-k", "iphone", "--price-min", "1000"])

    assert args.keyword == ["switch", "iphone"]
    assert args.price_min == 1000
    assert args.watch is False
