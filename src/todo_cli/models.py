from dataclasses import dataclass,field
from datetime import date

@dataclass
class Task:
    id: int
    content: str
    tag: str = ""
    done: bool = False
    priority: int = 2
    note: str = ""
    created: str = field(default_factory=lambda: date.today().isoformat())


    def __post_init__(self):
        if not 1<=self.priority<=3:
            raise ValueError("优先级错误，优先级只能在1-3范围内")

#测试用，不管
# if __name__ == "__main__":
#     t = Task(1, "买牛奶")
#     print(t)
#     print(t.created)  # 今天
#
#     try:
#         Task(2, "测试", priority=99)
#     except ValueError as e:
#         print("拦截了：", e)