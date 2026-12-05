import sys
from pathlib import Path

from todo_cli.cli import build_parser, user_data_dir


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

def test_user_data_dir_win32(monkeypatch):
    """Windows：%APPDATA%/<app>"""
    monkeypatch.setenv("APPDATA", r"C:\fake\AppData\Roaming")
    result = user_data_dir("todo-cli", "win32")
    assert result.parent == Path(r"C:\fake\AppData\Roaming")
    assert result.name == "todo-cli"

def test_user_data_dir_darwin():
    """macOS：~/Library/Application Support/<app>"""
    result = user_data_dir("todo-cli", "darwin")
    assert result.parent == Path.home() / "Library" / "Application Support"
    assert result.name == "todo-cli"

def test_user_data_dir_linux():
    """Linux：~/.local/share/<app>"""
    result = user_data_dir("todo-cli", "linux")
    assert result.parent == Path.home() / ".local" / "share"
    assert result.name == "todo-cli"

def test_user_data_dir_default_platform():
    """不传 platform 时，用 sys.platform（本机 win32）"""
    #验证默认值等于当前平台
    default = user_data_dir("todo-cli")
    explicit = user_data_dir("todo-cli", sys.platform)
    assert default == explicit