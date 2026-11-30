"""仓库级约束：跨技能共享的脚本片段必须保持一致。"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _source(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _block(text: str, start_marker: str, end_marker: str) -> str:
    start = text.index(start_marker)
    end = text.index(end_marker, start + len(start_marker))
    return text[start:end]


class ParityTests(unittest.TestCase):
    def test_preferences_py_identical(self) -> None:
        a = _source(ROOT / "yabo-explore" / "scripts" / "preferences.py")
        b = _source(ROOT / "yabo-plan" / "scripts" / "preferences.py")
        self.assertEqual(a, b, "yabo-explore 与 yabo-plan 的 preferences.py 必须逐字一致")

    def test_repo_map_and_audit_repo_shared_block_identical(self) -> None:
        a = _source(ROOT / "yabo-explore" / "scripts" / "repo_map.py")
        b = _source(ROOT / "yabo-govern" / "scripts" / "audit_repo.py")
        a_block = _block(a, "PRIORITY_SCRIPT_HINTS =", "def _prioritized_package_scripts")
        b_block = _block(b, "PRIORITY_SCRIPT_HINTS =", "def _prioritized_package_scripts")
        self.assertEqual(a_block, b_block, "repo_map.py 与 audit_repo.py 的共享入口发现代码必须逐字一致")

    def test_all_versions_are_0_1_0(self) -> None:
        for name in (
            "yabo-explore",
            "yabo-plan",
            "yabo-distribute",
            "yabo-code-review",
            "yabo-bug-fix",
            "yabo-govern",
        ):
            text = _source(ROOT / name / "SKILL.md")
            match = re.search(r'^\s*version:\s*"([^"]+)"', text, re.MULTILINE)
            self.assertIsNotNone(match, f"{name}/SKILL.md 缺少 version")
            self.assertEqual(match.group(1), "0.1.0", f"{name} 版本应为 0.1.0")

    def test_sync_installs_exists(self) -> None:
        self.assertTrue((ROOT / "scripts" / "sync_installs.py").is_file())


if __name__ == "__main__":
    unittest.main()
