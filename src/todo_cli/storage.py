import json
from pathlib import Path
from todo_cli.models import Task
from dataclasses import asdict
import os

class JsonStorage:

    def __init__(self, path: Path):
        self.path = path

    def load(self) -> tuple[int, list[Task]]:

        try:
            with open(self.path, 'r', encoding="utf-8-sig") as f:
                data = json.load(f)
                next_id = data['next_id']
                tasks_data = data['tasks']
                tasks = [Task(**d) for d in tasks_data]
            return next_id, tasks
        except FileNotFoundError:
            return 1, []
        except json.JSONDecodeError:
            raise ValueError("文件损坏")


    def save(self, next_id: int, tasks: list[Task]) -> None:
        list_file = {"next_id": next_id, "tasks": [asdict(t) for t in tasks]}
        tmp_path = self.path.with_suffix(".json.tmp")   #创建临时文件
        with open(tmp_path, 'w', encoding="utf-8") as f:
            json.dump(list_file, f, ensure_ascii=False, indent=2)
        os.replace(tmp_path, self.path)     #替换文件

#测试用，不用管
# if __name__ == "__main__":
#
#     s = JsonStorage(Path("test_tasks.json"))
#     s.save(3, [Task(1, "买牛奶"), Task(2, "修 bug")])
#
#     nid, tasks = s.load()
#     assert nid == 3
#     assert len(tasks) == 2
#     assert tasks[0].content == "买牛奶"
#     print("通过")
#
#     s.path.unlink()