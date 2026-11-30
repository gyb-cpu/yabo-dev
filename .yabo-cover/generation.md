# 生成记录 · yabo-dev 封面

## 工具与模式
- 执行模式：agent-native 配置（`~/.yabo-cover/config.json` 中 `mode=agent-native`），但当前宿主不具备多模态读图能力，无法做选帧 / 参考图核验，因此按「设计型封面卡片」适配：无视频帧输入，不传参考 Logo，避免模型虚构/篡改品牌标识，改用准确仓库名文字建立识别。
- 生图工具：`codex_image_generate`（gpt-image-2，high 质量）。
- 头像：用户配置未启用 `creator_portrait`，底图即最终图；无头像上传、无本地合成，故无 `portrait_composite.json`。

## 画幅与产物
| 画幅 | 请求尺寸 | 实际输出 | 最终文件 |
| --- | --- | --- | --- |
| 3:4 | 960x1280 | 1086x1448 | docs/cover/yabo-dev_3x4.png |
| 4:3 | 1280x960 | 1448x1086 | docs/cover/yabo-dev_4x3.png |
| 16:9 | 1280x720 | 1672x941 | docs/cover/yabo-dev_16x9.png |

三张均为有效 PNG（已用文件头签名核验），原始图保留在 DSH 宿主 `~/.dsh/dsh-codex-subscription/images/v1/...`，复制到仓库后未移动原文件。

原始图 sha256（宿主 attachment 标识）：
- 4:3：sha256:264bab44…
- 3:4：sha256:d720c35d…
- 16:9：sha256:3f57f954…

## 参考素材
- 无真实屏幕帧（本次输入为仓库文本，非视频/截图）。
- 无外置 Logo 作为图像参考（宿主不能核验参考图，按规范不强行传入，避免虚构品牌标识）。

## 提示词
- `cover_3x4.prompt.md` / `cover_4x3.prompt.md` / `cover_16x9.prompt.md`（生图前已写盘）。
