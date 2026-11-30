# yabo-dev 私有技能仓库

![yabo-dev 私有技能仓库封面](docs/cover/yabo-dev_4x3.png)

这是 6 个 yabo-dev 开发类 Agent Skill 的唯一维护源。它们覆盖代码库只读盘点、方案制定、任务派发、代码审查、缺陷定位与仓库治理，供个人在多台机器上通过同一个私有仓库安装和更新。

仓库采用标准技能仓库布局：技能位于 `skills/<name>/SKILL.md`，根部的 `.claude-plugin/marketplace.json` 声明插件市场清单；`npx skills add` 与 Claude Code 的 `/plugin marketplace add` 都能按标准方式发现这些技能。

> 本仓库为私有仓库。拉取与安装前需要先在本机登录 GitHub（`gh auth login` 或配置有 `repo` 权限的 PAT）；没有权限时 `npx skills add` 与 `git clone` 都会失败。

## 有什么用（Overview）

把原本散落在各台机器宿主目录里的 6 个技能，收敛到一处维护：改一次、推送一次，所有机器用同一条命令同步为真实副本。技能本身不依赖网络，安装与更新才需要访问本私有仓库。

| 技能 | 作用 | 版本 |
| --- | --- | --- |
| `yabo-explore` | 只读盘点陌生仓库的结构、调用链与可复用基建 | 0.1.0 |
| `yabo-plan` | 按复杂度分级写方案、内审挑刺并生成派发契约 | 0.1.0 |
| `yabo-distribute` | 把单次任务委托给多个外部 CLI Agent 并带回结果 | 0.1.0 |
| `yabo-code-review` | 按风险分级审查已完成的代码改动 | 0.1.0 |
| `yabo-bug-fix` | 原因不明缺陷的复现、根因定位与源头修复 | 0.1.0 |
| `yabo-govern` | 长期项目的文档/规范治理、快慢测试分层与分支看板 | 0.1.0 |

## 安装（Install / Quickstart）

先登录 GitHub，再安装或克隆：

```powershell
gh auth login
```

把下面这句话发给你的 Agent（把私有仓库地址交给它）：

```text
请帮我安装这个 Skill：https://github.com/gyb-cpu/yabo-dev
```

或用命令行安装（私有仓库会使用本机已配置的 GitHub 凭据）：

```bash
npx skills add gyb-cpu/yabo-dev --all -g
npx skills add gyb-cpu/yabo-dev --skill yabo-explore -g
npx skills add gyb-cpu/yabo-dev --list
```

上面第一条安装全部 6 个技能到所有检测到的 Agent（全局），第二条只装 `yabo-explore`，第三条列出仓库里的全部技能。

Claude Code 也可以按插件市场方式安装：

```text
/plugin marketplace add gyb-cpu/yabo-dev
/plugin install yabo-dev@yabo-dev
```

要把 6 个技能一次性分发到四个宿主目录，克隆本仓库后运行随附脚本：

```powershell
git clone https://github.com/gyb-cpu/yabo-dev.git ~/yabo-dev
python ~/yabo-dev/scripts/sync_installs.py --copy-to ~/.dsh/skills ~/.claude/skills ~/.agents/skills ~/.codex/skills
```

脚本只做真实副本复制，不建 Windows junction 或符号链接；只覆盖上表 6 个技能，遇到同名但内容不同的已有技能会停下，不盲目覆盖。更新时先 `git pull`，再跑同一条同步命令即可。核对安装状态：

```powershell
python ~/yabo-dev/scripts/sync_installs.py --copy-to ~/.dsh/skills ~/.claude/skills ~/.agents/skills ~/.codex/skills --check
```

## 使用（Usage）

各技能由 Agent 按触发条件自动加载，无需手工调用脚本。日常用法：直接向 Agent 描述任务，例如「用 yabo-plan 给我一个方案」「用 yabo-code-review 审一下这次改动」。完整触发条件与流程写在各技能的 `SKILL.md`。

`yabo-distribute` 依赖本机已安装并登录的外部 Agent CLI，第一次使用时会自动发现并让你选择启用哪些。

## 配置（Config / Setup）

技能源码不含任何密钥或个人绝对路径，配置全部落在用户主目录，不进本仓库。每台机器按需初始化：

- 个人偏好：`python ~/.dsh/skills/yabo-explore/scripts/preferences.py`（默认写 `~/.yabo-dev/preferences.md`，可用 `YABO_DEV_HOME` 改位置；`yabo-plan` 的 `scripts/preferences.py` 与其逐字一致，共用该文件）。
- `yabo-distribute` 配置：首次委托时按提示完成，写在 `~/.yabo-distribute/config.json`（可用 `YABO_DISTRIBUTE_HOME` 改位置）。不要从别的机器复制 `onboarded: true` 状态。
- 外部 Agent CLI 的登录态与模型配置由各自工具管理，本仓库不保存凭据。

无需额外配置即可使用 `yabo-explore`、`yabo-plan`、`yabo-code-review`、`yabo-bug-fix`、`yabo-govern`。

## 兼容性与依赖（Compatibility）

- 运行环境：Python 3.10+（所有脚本仅用标准库）。技能本身宿主中立，已在 DeepSeek Harness、Claude Code、Codex 等宿主安装使用。
- 平台：`yabo-explore`/`yabo-plan`/`yabo-code-review`/`yabo-bug-fix`/`yabo-govern` 跨平台可用；`yabo-distribute` 的 Windows/Linux 外部 Agent 派发尚未实机验证，macOS 已实测部分 Runner。
- 浏览器类依赖：本仓库这 6 个技能不需要 Chrome / Node；它们属于另外的技能，不在本仓库范围。
- 网络：仅安装/更新私有仓库与首次登录需要网络；技能执行本身不联网（除非你主动使用 `yabo-distribute` 派发任务）。

## 边界、数据与权限（Privacy / Security）

- 本仓库只存技能源码与治理脚本，不存 API Key、Cookie、GitHub 凭据、`~/.yabo-replace/profile.json` 或任何本机绝对路径。
- `sync_installs.py` 只写四个宿主 skills 目录，且只覆盖受管的 6 个技能；遇到 junction / 符号链接会拒绝删除，避免误伤。
- `yabo-distribute` 派发任务时会把任务内容交给所选外部 Agent 及其模型服务，可能产生费用；不要在任务里放密钥。
- 首次安装与更新需要仓库读权限；不要通过后门方式绕过私有仓库权限控制。

## 维护与验证

每次改动后在本仓库根目录运行。有测试目录的技能共 4 个（`yabo-plan` 与 `yabo-bug-fix` 当前没有 tests 目录，无需为它们单独跑）：

```powershell
python -m unittest discover -s tests -p "test_*.py" -v
python -m unittest discover -s skills/yabo-explore/tests -p "test_*.py" -v
python -m unittest discover -s skills/yabo-code-review/tests -p "test_*.py" -v
python -m unittest discover -s skills/yabo-govern/tests -p "test_*.py" -v
```

`yabo-distribute` 的测试依赖模拟外部 Agent CLI，在 Windows 上会因 `[WinError 193]` 大量失败（源工作区同样如此，属已知环境限制，macOS/Linux 为实际支持平台），排障时再单独跑：

```powershell
python -m unittest discover -s skills/yabo-distribute/tests -p "test_*.py" -v
```

从仓库根用 `-s .` 发现不到各技能里的测试（缺少 `__init__.py` 递归包），必须按上面每个技能目录分别跑。

结构校验（校验器随仓库放在 `tools/`，避免依赖外部副本）：

```powershell
python tools/validate_skill.py --public --weak-model --universal skills/yabo-explore
# 其余 5 个技能同理
```

这里不加 `--strict`：`yabo-distribute` 的 description 在当前源码里有「超过推荐上限」的警告，加 `--strict` 会把它当成硬失败，而本次迁移不改技能正文。警告仍会显示，不掩盖问题。

各技能版本统一从 `0.1.0` 起算，发布时打 `v0.1.0` 之类的 tag，变更记入 [CHANGELOG.md](CHANGELOG.md)。

## License

[MIT](LICENSE) © gyb-cpu
