from pathlib import Path
from storage import JsonStorage
from manager import TaskManager

path = Path("test_mgr.json")
path.unlink(missing_ok=True)

m = TaskManager(JsonStorage(path))

# 添加
t1 = m.add("买牛奶", tag="生活")
t2 = m.add("修 bug", tag="工作", priority=1)
assert t1.id == 1 and t2.id == 2

# 查询
assert len(m.list()) == 2
assert len(m.list(tag="生活")) == 1
assert len(m.list(done=False)) == 2
assert len(m.list(done=True)) == 0

# 标记完成
m.mark_done(1)
assert len(m.list(done=True)) == 1
assert len(m.list(done=False)) == 1

# 不存在的任务
try:
    m.mark_done(99)
    raise AssertionError("应该抛异常")
except ValueError:
    pass

# 删除
removed = m.remove(2)
assert removed.id == 2
assert len(m.list()) == 1

# 持久化
m2 = TaskManager(JsonStorage(path))
assert len(m2.list()) == 1
assert m2.list()[0].content == "买牛奶"
assert m2.list()[0].done is True

# 统计
s = m2.stats()
assert s["total"] == 1
assert s["done"] == 1
assert s["pending"] == 0
assert s["by_tag"]["生活"] == 1

print("全部通过")
path.unlink()