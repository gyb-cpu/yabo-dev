# Changelog

## 0.1.0

- 将 `yabo-explore`、`yabo-plan`、`yabo-distribute`、`yabo-code-review`、`yabo-bug-fix`、`yabo-govern` 从 `D:\AI\YaBo` 拆分为独立私有仓库，作为唯一维护源。
- 6 个技能版本统一从 `0.1.0` 起算。
- 新增 `scripts/sync_installs.py`：把 6 个技能以真实副本分发到四个宿主目录，只 copy、不建 junction。
- 新增根层 `tests/test_parity.py`：守住 `preferences.py` 双份一致、`repo_map.py` ↔ `audit_repo.py` 共享片段一致、版本统一等约束。
- 新增 `tools/validate_skill.py` 及依赖，作为仓库自带的结构校验开发依赖。
- 新增 README、LICENSE、`.gitignore` 与 CI。
- 按标准技能仓库布局把 6 个技能移入 `skills/<name>/`，新增 `.claude-plugin/marketplace.json` 插件市场清单，使 `npx skills add` 与 `/plugin marketplace add` 可发现。
