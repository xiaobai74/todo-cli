import pytest

from todo_cli.models import Task

def test_default_values():
    t = Task(1, "买牛奶")
    assert t.done is False
    assert t.tag == ""
    assert t.priority == 2
    assert t.note == ""

@pytest.mark.parametrize("priority", [1, 2, 3])
def test_valid_priority(priority):
    t = Task(1, "测试", priority=priority)
    assert t.priority == priority

@pytest.mark.parametrize("priority", [0, 4, -1, 99])
def test_invalid_priority(priority):
    with pytest.raises(ValueError):
        Task(1, "测试", priority=priority)