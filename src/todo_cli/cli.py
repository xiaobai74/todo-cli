from argparse import ArgumentParser
from todo_cli.storage import JsonStorage
from todo_cli.manager import TaskManager
from pathlib import Path
import os
import sys


def build_parser() -> ArgumentParser:
    parser = ArgumentParser(prog="todo", description="一个任务清单工具")
    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
        metavar="<命令>",  # ← 替换 {add,list,done,rm,stats}
        help="要执行的命令",
    )

    #子命令add
    p_add = subparsers.add_parser("add", help="添加任务")
    p_add.add_argument("content", help="任务内容")

    p_add.add_argument("--priority", help="任务优先级", type=int, default=2)
    p_add.add_argument("--note", help="任务备注", default="")
    p_add.add_argument("--tag", help="任务标签",default="")

    #子命令list
    p_list = subparsers.add_parser("list", help="查看任务列表")
    p_list.add_argument("--tag", default=None)
    # 创建互斥组
    group = p_list.add_mutually_exclusive_group()
    group.add_argument("--done", help="只看已完成", default=None,action="store_true")
    group.add_argument("--pending", help="只看未完成",action="store_true", default=None)

    #子命令done
    p_done = subparsers.add_parser("done", help="标记任务状态")
    p_done.add_argument("id",help="任务id", type=int)

    #子命令remove
    p_rm = subparsers.add_parser("rm",help="删除任务")
    p_rm.add_argument("id",help="任务id", type=int)

    #子命令stats
    p_stats = subparsers.add_parser("stats",help="统计任务数据")

    return parser

def cmd_add(manager, args):
    task = manager.add(
        args.content,
        tag=args.tag,
        priority=args.priority,
        note=args.note,
    )
    print(f"√ 已添加 #{task.id}: {task.content}")

def cmd_list(manager, args):
    done_filter = None
    if args.done:
        done_filter = True
    elif args.pending:
        done_filter = False
    tasks = manager.list(tag=args.tag, done=done_filter)

    print(f"{'#':<4}{'状态':<6}{'内容':<16}{'标签':<8}{'优先级':>4}")
    print("-" * 42)
    if not tasks:
        print("（没有匹配的任务）")
        return
    for t in tasks:
        mark = "[√]" if t.done else "[ ]"
        print(f"{t.id:<4}{mark:<6}{t.content:<16}{t.tag:<8}{t.priority:>4}")

def cmd_done(manager, args):
    try:
        manager.mark_done(args.id)
    except ValueError as e:
        print(f"❌ {e}")
    else:
        print(f"√任务{args.id}已标记为完成")

def cmd_rm(manager, args):
    try:
        manager.remove(args.id)
    except ValueError as e:
        print(f"❌ {e}")
    else:
        print(f"√任务{args.id}已移除")

def cmd_stats(manager, args):
    stats = manager.stats()
    print("=" * 24)
    print(f"  总数      {stats['total']:>4}")
    print(f"  已完成    {stats['done']:>4}")
    print(f"  未完成    {stats['pending']:>4}")
    print("=" * 24)

    by_tag = stats["by_tag"]
    if by_tag:
        print("  按标签：")
        for tag, count in by_tag.most_common():
            name = tag or "（无标签）"
            print(f"    {name:<10}{count:>4}")

def user_data_dir(app_name: str, platform: str | None = None) -> Path:
    """返回当前系统上[用户数据] 该放的目录。"""
    platform = platform or sys.platform  #不传就取真实平台
    if platform == "win32":
        base = Path(os.environ["APPDATA"])
    elif platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path.home() / ".local" / "share"
    return base / app_name

def get_data_file() -> Path:
    env_dir = os.environ.get("TODO_DATA_DIR")
    if env_dir:
        data_dir = Path(env_dir)
    else:
        data_dir = user_data_dir("todo-cli")
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir / "tasks.json"

def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    manager = TaskManager(JsonStorage(get_data_file()))

    handlers = {
        "add": cmd_add,
        "list": cmd_list,
        "done": cmd_done,
        "rm": cmd_rm,
        "stats": cmd_stats,
        }           #将函数方法通过对象方式调用，简化调用代码
    handler = handlers[args.command]
    try:
        handler(manager, args)
    except ValueError as e:
        print(f"❌ {e}")
        raise SystemExit(1)

if __name__ == "__main__":
    main()