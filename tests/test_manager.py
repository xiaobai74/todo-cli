import pytest

from todo_cli.storage import JsonStorage
from todo_cli.manager import TaskManager


@pytest.fixture
def manager(tmp_path):
    return TaskManager(JsonStorage(tmp_path / "tasks.json"))


def test_add_assigns_incrementing_ids(manager):
    t1 = manager.add("买牛奶", tag="生活")
    t2 = manager.add("修 bug", tag="工作", priority=1)
    assert t1.id == 1
    assert t2.id == 2

@pytest.mark.parametrize("tag, expected", [
    (None, 2),
    ("生活", 1),
    ("工作", 1),
    ("不存在", 0),
])
def test_list_filters_by_tag(manager, tag, expected):
    manager.add("买牛奶", tag="生活")
    manager.add("修 bug", tag="工作")

    assert len(manager.list(tag= tag)) == expected


def test_mark_done(manager):
    t = manager.add("买牛奶")
    manager.mark_done(t.id)

    done = manager.list(done=True)
    assert len(done) == 1
    assert done[0].done is True


def test_mark_done_missing_raises(manager):
    with pytest.raises(ValueError):
        manager.mark_done(99)


def test_remove(manager):
    t = manager.add("买牛奶")
    removed = manager.remove(t.id)

    assert removed.id == t.id
    assert len(manager.list()) == 0


def test_persistence(tmp_path):
    # 这个测试要两个 manager，所以不用 fixture
    path = tmp_path / "tasks.json"

    m1 = TaskManager(JsonStorage(path))
    m1.add("买牛奶")

    m2 = TaskManager(JsonStorage(path))
    assert len(m2.list()) == 1

def test_stats(manager):
    manager.add("买牛奶", tag="生活")
    t2 = manager.add("修bug", tag="工作")
    manager.mark_done(t2.id)

    s = manager.stats()

    assert s["total"] == 2
    assert s["done"] == 1
    assert s["pending"] == 1
    assert s["by_tag"]["生活"] == 1
    assert s["by_tag"]["工作"] == 1