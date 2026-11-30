"""仓库级约束：跨技能共享的脚本片段必须保持一致，且仓库结构符合标准技能仓库布局。"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
MANAGED_SKILLS = (
    "yabo-explore",
    "yabo-plan",
    "yabo-distribute",
    "yabo-code-review",
    "yabo-bug-fix",
    "yabo-govern",
)


def _source(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _block(text: str, start_marker: str, end_marker: str) -> str:
    start = text.index(start_marker)
    end = text.index(end_marker, start + len(start_marker))
    return text[start:end]


class ParityTests(unittest.TestCase):
    def test_preferences_py_identical(self) -> None:
        a = _source(SKILLS / "yabo-explore" / "scripts" / "preferences.py")
        b = _source(SKILLS / "yabo-plan" / "scripts" / "preferences.py")
        self.assertEqual(a, b, "yabo-explore 与 yabo-plan 的 preferences.py 必须逐字一致")

    def test_repo_map_and_audit_repo_shared_block_identical(self) -> None:
        a = _source(SKILLS / "yabo-explore" / "scripts" / "repo_map.py")
        b = _source(SKILLS / "yabo-govern" / "scripts" / "audit_repo.py")
        a_block = _block(a, "PRIORITY_SCRIPT_HINTS =", "def _prioritized_package_scripts")
        b_block = _block(b, "PRIORITY_SCRIPT_HINTS =", "def _prioritized_package_scripts")
        self.assertEqual(a_block, b_block, "repo_map.py 与 audit_repo.py 的共享入口发现代码必须逐字一致")

    def test_all_versions_are_0_1_0(self) -> None:
        for name in MANAGED_SKILLS:
            text = _source(SKILLS / name / "SKILL.md")
            match = re.search(r'^\s*version:\s*"([^"]+)"', text, re.MULTILINE)
            self.assertIsNotNone(match, f"{name}/SKILL.md 缺少 version")
            self.assertEqual(match.group(1), "0.1.0", f"{name} 版本应为 0.1.0")

    def test_marketplace_lists_all_skills(self) -> None:
        manifest = json.loads(_source(ROOT / ".claude-plugin" / "marketplace.json"))
        listed = {
            path.removeprefix("./skills/").removesuffix("/")
            for plugin in manifest["plugins"]
            for path in plugin["skills"]
        }
        self.assertEqual(listed, set(MANAGED_SKILLS), "marketplace.json 必须恰好列出 6 个受管技能")
        for name in MANAGED_SKILLS:
            self.assertTrue((SKILLS / name / "SKILL.md").is_file(), f"缺少 {name}/SKILL.md")

    def test_sync_installs_exists(self) -> None:
        self.assertTrue((ROOT / "scripts" / "sync_installs.py").is_file())


if __name__ == "__main__":
    unittest.main()
