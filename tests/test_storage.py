import pytest

import json
from todo_cli.storage import JsonStorage
from todo_cli.models import Task

def test_load_missing_file_returns_empty(tmp_path):
    storage = JsonStorage(tmp_path / "not_exist.json")
    next_id, tasks = storage.load()

    assert next_id == 1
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

def test_load_file_with_bom(tmp_path):
    """记事本存的带 BOM 文件也能正常读（Day10 修的 bug）。"""
    path = tmp_path / "tasks.json"
    path.write_text(
        '{"next_id": 3, "tasks": [{"id": 1, "content": "买牛奶"}]}',
        encoding= "utf-8-sig",
    )

    next_id, tasks = JsonStorage(path).load()

    assert next_id == 3
    assert tasks[0].content == "买牛奶"

def test_save_atomic_on_crash(tmp_path, monkeypatch):
    """写到一半崩溃时，原文件必须完好（原子写入的核心保证）。"""
    path = tmp_path / "tasks.json"
    storage = JsonStorage(path)

    #先保存一份正常数据
    storage.save(2, [Task(1, "买牛奶")])

    #把json.dump 换成"一调用就崩溃"的假函数
    def boom(*args, **kwargs):
        raise RuntimeError("模拟崩溃")
    monkeypatch.setattr(json, "dump", boom)
    #这次的操作将会崩溃
    with pytest.raises(RuntimeError):
        storage.save(3, [Task(1, "买牛奶"), Task(2, "修 bug")])

    #断言，崩溃后原来的数据还在吗
    next_id, tasks = storage.load()
    assert next_id == 2
    assert len(tasks) == 1