import pytest

from todo_cli.storage import JsonStorage
from todo_cli.models import Task

def test_load_missing_file_returns_empty(tmp_path):
    storage = JsonStorage(tmp_path / "not_exist.json")
    next_id, tasks = storage.load()

    assert next_id == 99 #测试改动位置
    assert tasks == []

def test_load_corrupted_file_raises(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("这不是 JSON",encoding= "utf-8")

    with pytest.raises(ValueError, match="文件损坏"):
        JsonStorage(path).load()

def test_save_and_load_roundtrip(tmp_path):

    storage = JsonStorage(tmp_path / "tasks.json")
    storage.save(3, [Task(1,"买牛奶"), Task(2, "修 bug")])

    next_id, tasks = storage.load()

    assert next_id == 3
    assert len(tasks) == 2
    assert tasks[0].content == "买牛奶"