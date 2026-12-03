from todo_cli.cli import build_parser


def test_parser_add():
    parser = build_parser()
    args = parser.parse_args(["add", "买牛奶", "--tag", "生活"])

    assert args.command == "add"
    assert args.content == "买牛奶"
    assert args.tag == "生活"
    assert args.priority == 2      # 默认值


def test_parser_list_defaults():
    parser = build_parser()
    args = parser.parse_args(["list"])

    assert args.command == "list"
    assert args.tag is None
    assert args.done is None
    assert args.pending is None