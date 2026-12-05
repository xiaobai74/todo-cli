"""测试公共 fixture。

## 本机环境适配（不是业务逻辑）

pytest 内置的 ``tmp_path`` 用 ``mkdir(mode=0o700)`` 建目录
（见 ``_pytest/tmpdir.py`` 第 198 行）。

在 Windows + 当前安全策略下（目录 ACL 里有 ``Everyone:(CI)(DENY)(DC)``），
``mode=0o700`` 建出来的目录**连创建者自己都无法访问**，
所有用到 ``tmp_path`` 的测试都会报：

    PermissionError: [WinError 5] 拒绝访问。

这里覆盖内置的 ``tmp_path``，改用默认权限（0o777）。
CI 跑在 ubuntu 上不会触发这个问题，覆盖后行为等价（都只是给测试一个空的临时目录）。

## 排查记录（为什么能确定是这个原因）

    os.makedirs(p)              -> 可访问
    os.makedirs(p, mode=0o700)  -> PermissionError
    os.makedirs(p, mode=0o777)  -> 可访问
"""
from __future__ import annotations

import shutil
import uuid
from pathlib import Path

import pytest

_TMP_ROOT = Path(__file__).resolve().parent / "_tmp"


@pytest.fixture
def tmp_path():
    """临时目录（默认权限版，替代内置的 0o700 实现）。"""
    _TMP_ROOT.mkdir(parents=True, exist_ok=True)
    path = _TMP_ROOT / uuid.uuid4().hex[:8]
    path.mkdir()                      # 不传 mode，用系统默认权限
    yield path
    shutil.rmtree(path, ignore_errors=True)
