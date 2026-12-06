import functools
from typing import Any

from todo_cli.models import Task
from todo_cli.storage import JsonStorage
from collections import Counter

def persists(func):
    @functools.wraps(func)
    def wrapper(self,*args, **kwargs):
        result = func(self,*args, **kwargs)
        self._save()
        return result
    return wrapper

class TaskManager:

    def __init__(self, storage: JsonStorage) -> None:
        self.next_id: int
        self.tasks: list[Task]
        self.storage: JsonStorage = storage
        self.next_id,self.tasks = storage.load()

    def _save(self) -> None:
        self.storage.save(next_id=self.next_id,tasks=self.tasks)

    @persists
    def add(self, content: str, tag:str="", priority:int=2, note:str="") -> Task:
        """添加任务，返回新任务。"""
        task_id: int = str(self.next_id)
        task = Task(id=self.next_id, content=content, tag=tag, priority=priority, note=note)
        self.tasks.append(task)
        self.next_id += 1
        return task

    def list(self, tag: str | None=None, done: bool | None=None) -> list[Task]:
        """列出任务。"""
        result:list[Task] = []
        for task in self.tasks:
            if tag is not None and task.tag != tag:
                continue
            if done is not None and task.done != done:
                continue
            result.append(task)
        return result

    @persists
    def mark_done(self, task_id: int) -> Task:
        """标记完成。"""
        for t in self.tasks:
            if t.id == task_id:
                t.done = True
                return t
        raise ValueError(f"任务{task_id}不存在")

    @persists
    def remove(self, task_id: int) -> Task:
        for i, t in enumerate(self.tasks): #enumerate会返回索引和元素
            if t.id == task_id:
                return self.tasks.pop(i)  # ← 按索引删，返回被删的
        raise ValueError(f"任务 {task_id} 不存在")

    def stats(self) -> dict[str, Any]:
        """返回统计数据。"""
        #需要注意Task不可哈希，即Task可变，不能直接使用Counter
        total = len(self.tasks)
        done = sum(1 for task in self.tasks if task.done) #符合条件sum加1
        pending = total - done
        by_tag = Counter(task.tag for task in self.tasks)

        return{
                "total": total,
                "done": done,
                "pending": pending,
                "by_tag": by_tag,
            }