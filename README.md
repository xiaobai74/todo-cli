# Todo CLI

[![Tests](https://github.com/xiaobai74/todo-cli/actions/workflows/test.yml/badge.svg)](https://github.com/xiaobai74/todo-cli/actions/workflows/test.yml)

一个在终端里管理待办事项的工具。数据存在本地，关掉再开还在。

## 功能

- 添加任务（支持标签、优先级、备注）
- 查看任务，可按标签或完成状态筛选
- 标记任务完成
- 删除任务
- 统计总数、完成率和标签分布
- 数据持久化到本地 JSON 文件

## 环境要求

- Python 3.12+
- 无第三方依赖（只用标准库）

## 快速开始

```bash
# 1. 进入项目目录
cd 04-todo-cli

# 2. 看命令列表
python cli.py --help
```

## 使用示例

### 添加任务

```bash
$ python cli.py add "买牛奶" --tag 生活
√ 已添加 #1: 买牛奶

$ python cli.py add "修 bug" --tag 工作 --priority 1
√ 已添加 #2: 修 bug
```

### 查看任务

```bash
$ python cli.py list
#   状态    内容            标签    优先级
------------------------------------------
1   [ ]    买牛奶          生活       2
2   [ ]    修 bug          工作       1
```

### 按条件筛选

```bash
$ python cli.py list --tag 生活
#   状态    内容            标签    优先级
------------------------------------------
1   [ ]    买牛奶          生活       2

$ python cli.py list --pending
#   状态    内容            标签    优先级
------------------------------------------
1   [ ]   买牛奶            生活     2
2   [ ]   修 bug           工作     1
```

### 标记完成

```bash
$ python cli.py done 1
√ 任务1已标记为完成
```

### 删除任务

```bash
$ python cli.py rm 2
√ 任务2已移除
```

### 统计

```bash
$ python cli.py stats
================================
  总数        1
  已完成      1
  未完成      0
================================
  按标签：
    生活          1
```

## 数据存储

数据保存在项目目录下的 `tasks.json`。

`next_id` 记录下一个要分配的编号，只增不减。

```json
{
  "next_id": 3,
  "tasks": [
    {
      "id": 1,
      "content": "买牛奶",
      "tag": "生活",
      "done": true,
      "priority": 2,
      "note": "",
      "created": "2026-12-01"
    }
  ]
}
```

## 项目结构

| 文件 | 职责 |
|---|---|
| `models.py` | Task 数据类 |
| `storage.py` | JSON 读写 |
| `manager.py` | 业务逻辑（增删改查、统计） |
| `cli.py` | 命令行解析与输出显示 |
| `tasks.json` | 数据文件 |

## 已知限制

- 中文在终端里对齐会歪
- 无法修改已有任务的内容（只能删了重加）
- 没有备份和恢复
- 没有并发保护（多进程同时写会冲突）