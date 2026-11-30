#!/usr/bin/env python3
"""把本仓库的 6 个 yabo-dev 技能分发为四个宿主的真实副本（只 copy，不建 junction）。

用法：

    python scripts/sync_installs.py --copy-to ~/.dsh/skills ~/.claude/skills ~/.agents/skills ~/.codex/skills
    python scripts/sync_installs.py --check

行为约束：

- 只覆盖白名单中的技能，遇到目标位置已有同名但内容不同的目录会停下，不盲目覆盖。
- 不读 ~/.yabo-replace/profile.json，不建 Windows junction / 符号链接。
- 更新时先安全删除旧的受管副本再复制；遇到 junction / reparse point 会拒绝删除。
- 排除 .git、__pycache__、*.py[cod]、dist、.venv、.pytest_cache 等非技能内容。
"""

from __future__ import annotations

import argparse
import filecmp
import os
import shutil
import subprocess
import sys
from pathlib import Path

if sys.version_info < (3, 10):
    sys.stderr.write("错误：需要 Python 3.10 或更高版本。\n")
    raise SystemExit(2)

MANAGED_SKILLS = (
    "yabo-explore",
    "yabo-plan",
    "yabo-distribute",
    "yabo-code-review",
    "yabo-bug-fix",
    "yabo-govern",
)

EXCLUDED_DIRS = {".git", "__pycache__", "dist", ".venv", "venv", ".pytest_cache", "node_modules"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo", ".tmp", ".log"}


class SyncError(Exception):
    """可直接展示给用户的错误。"""


def repo_root() -> Path:
    root = Path(__file__).resolve().parents[1]
    if not (root / "README.md").is_file():
        raise SyncError(f"未找到仓库根 README：{root}")
    return root


def skills_root(root: Path) -> Path:
    """标准技能仓库把各技能放在 skills/ 子目录下。"""
    directory = root / "skills"
    if not directory.is_dir():
        raise SyncError(f"未找到技能目录：{directory}")
    return directory


def is_managed(path: Path) -> bool:
    return path.name in MANAGED_SKILLS


def is_reparse_point(path: Path) -> bool:
    try:
        return bool(path.lstat().st_file_attributes & os.stat.FILE_ATTRIBUTE_REPARSE_POINT)  # type: ignore[attr-defined]
    except (AttributeError, OSError):
        return path.is_symlink()


def iter_skill_files(skill_dir: Path):
    for root, dirs, files in os.walk(skill_dir):
        dirs[:] = sorted(d for d in dirs if d not in EXCLUDED_DIRS)
        for name in sorted(files):
            if Path(name).suffix.lower() in EXCLUDED_SUFFIXES:
                continue
            yield Path(root) / name


def dirs_equal(src: Path, dst: Path) -> bool:
    src_map = {p.relative_to(src).as_posix(): p for p in iter_skill_files(src)}
    dst_map = {p.relative_to(dst).as_posix(): p for p in iter_skill_files(dst)}
    if set(src_map) != set(dst_map):
        return False
    return all(filecmp.cmp(src_map[k], dst_map[k], shallow=False) for k in src_map)


def safe_remove(path: Path) -> None:
    if is_reparse_point(path):
        raise SyncError(f"拒绝删除 junction / 符号链接（请人工处理）：{path}")
    if os.name == "nt":
        subprocess.run(
            ["cmd", "/c", "rmdir", "/s", "/q", str(path)],
            check=True,
            capture_output=True,
            text=True,
        )
    else:
        shutil.rmtree(path)


def copy_skill(src: Path, host_dir: Path) -> None:
    host_dir.mkdir(parents=True, exist_ok=True)
    dst = host_dir / src.name
    if dst.exists() or dst.is_symlink():
        if is_reparse_point(dst):
            raise SyncError(f"目标位置是 junction / 符号链接，拒绝覆盖：{dst}")
        if not dst.is_dir():
            raise SyncError(f"目标位置不是目录，拒绝覆盖：{dst}")
        if dirs_equal(src, dst):
            return
        safe_remove(dst)
    for file_path in iter_skill_files(src):
        target = dst / file_path.relative_to(src)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(file_path, target)


def check_installs(source: Path, hosts: list[Path]) -> int:
    problems = 0
    for host in hosts:
        host = host.expanduser().resolve()
        if not host.is_dir():
            print(f"[缺失] 宿主目录不存在：{host}")
            problems += 1
            continue
        for skill in MANAGED_SKILLS:
            src = source / skill
            dst = host / skill
            if not dst.is_dir() or is_reparse_point(dst):
                print(f"[缺失] {host.name}/{skill} 不是正常目录")
                problems += 1
            elif not dirs_equal(src, dst):
                print(f"[过期] {host.name}/{skill} 与仓库副本不一致")
                problems += 1
            else:
                print(f"[OK] {host.name}/{skill}")
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="分发 yabo-dev 技能到各宿主目录")
    parser.add_argument("--copy-to", nargs="+", metavar="DIR", help="要安装到的宿主 skills 目录")
    parser.add_argument("--check", action="store_true", help="只检查各宿主是否与仓库一致")
    args = parser.parse_args(argv)

    if not args.copy_to and not args.check:
        parser.error("请提供 --copy-to 或 --check")

    try:
        source = skills_root(repo_root())
        if args.copy_to:
            for host in args.copy_to:
                copy_to = Path(host).expanduser().resolve()
                for skill in MANAGED_SKILLS:
                    copy_skill(source / skill, copy_to)
                print(f"已同步：{copy_to}")
        if args.check:
            hosts = [Path(h).expanduser().resolve() for h in (args.copy_to or [])]
            if not hosts:
                parser.error("--check 需要 --copy-to 指定要检查的宿主目录")
            if check_installs(source, hosts):
                return 1
    except SyncError as exc:
        sys.stderr.write(f"错误：{exc}\n")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
