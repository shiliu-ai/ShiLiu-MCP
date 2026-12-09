[中文](README.zh-CN.md) | [English](README.md)

<p align="center">
  <img src="shiliu_logo.png" alt="石榴数字人 ShiLiu" width="320" />
</p>

### 石榴 MCP 服务器 — 数字人、声音克隆与视频生成

基于石榴 API 的 MCP 服务器，将数字人创建、音色克隆、视频生成的功能引入任意支持 MCP 的客户端（如 Claude Desktop、Cline、OpenAI Agents）。通过标准的 stdio 接口提供一组精简而实用的工具：管理积分、获取数字人与音色、从图片/视频 URL 创建数字人、根据文本生成视频，以及查询生成进度与结果。

- 功能：
  - 查询账户剩余积分
  - 获取数字人列表与音色列表
  - 通过图片 URL 创建数字人
  - 通过视频 URL 创建数字人
  - 通过音频 URL 克隆音色，声音模型默认 V3.0，可选 V2.0 / V1.0
  - 用自己的音色把文本合成语音，保存为本地 mp3
  - 选择数字人与音色，根据文本创建视频
  - 语音参数：语速 / 音量 / 音调，V2.0 / V3.0 音色还可指定语种与情感
  - 查询数字人、音色与视频的生成状态

---

### 环境要求

- Python >= 3.12
- 石榴 API Key（环境变量 `SHILIU_API_KEY`）
- 可选：使用 `uv` 管理依赖

---

### 安装

```bash
# 推荐使用 uv
uv sync

# 或者使用 pip（如需开发，建议可编辑安装）
pip install -e .
```

---

### 配置

在项目根目录创建 `.env` 或导出环境变量：

```bash
# 必填
SHILIU_API_KEY=your_api_key_here

# 可选：text_to_speech 保存 mp3 的目录（默认 ~/Desktop，不存在时为用户主目录）
SHILIU_OUTPUT_DIR=~/Desktop/shiliu

# 可选（当前运行方式并非必须）
MCP_HOST=127.0.0.1
MCP_PORT=8000
```

如何获取 API Key：访问 `https://shiliu.chat` 联系我们获取

---

### 本地运行

你可以直接运行或通过安装后的命令运行：

```bash
# 方式一：直接运行源码
python server.py --api-key YOUR_API_KEY

# 方式二：通过入口命令（安装后可用）
shiliu-mcp --api-key YOUR_API_KEY

# 方式三：以模块方式运行（若已安装为包）
python -m shiliu_mcp.server --api-key YOUR_API_KEY
```

说明：
- 该服务器基于 MCP 的 FastMCP 运行时，通常由 MCP 客户端以 stdio 方式拉起。
- 若未传入 `--api-key`，请确保环境变量或 `.env` 中已设置 `SHILIU_API_KEY`。

---

### 接入 MCP 客户端

以 Claude Desktop 为例（根据你的环境调整路径与命令）：

```json
{
  "mcpServers": {
    "shiliu": {
      "command": "python",
      "args": ["server.py"],
      "env": {
        "SHILIU_API_KEY": "your_api_key_here"
      }
    }
  }
}
```

如果已安装可执行命令（`shiliu-mcp`）：

```json
{
  "mcpServers": {
    "shiliu": {
      "command": "shiliu-mcp",
      "args": [],
      "env": {
        "SHILIU_API_KEY": "your_api_key_here"
      }
    }
  }
}
```

---

### 可用的 MCP 工具

| 工具名 | 说明 | 参数 |
| --- | --- | --- |
| `get_remaining_credits` | 查询剩余积分 | - |
| `get_avatar_list` | 获取数字人列表 | - |
| `create_avatar_by_image` | 通过图片 URL 创建数字人 | `image_url`、`title?` |
| `create_avatar_by_video` | 通过视频 URL 创建数字人 | `video_url`、`title?` |
| `get_avatar_generation_status` | 查询数字人生成状态 | `avatar_id` |
| `get_speaker_list` | 获取音色列表 | - |
| `create_speaker` | 通过音频 URL 克隆音色 | `audio_url`、`title?`、`model?`（默认 `V3.0` / `V2.0` / `V1.0`） |
| `get_speaker_generation_status` | 查询音色生成状态 | `speaker_id` |
| `text_to_speech` | 文本合成语音，保存为本地 mp3 | `speaker_id`、`text`、`output_path?`、`language?`、`emotion?`、`speed_ratio?`、`volume_ratio?`、`pitch_ratio?` |
| `create_video_by_text` | 根据文本创建视频 | `avatar_id`、`speaker_id`、`text`、`title?`、`language?`、`emotion?`、`speed_ratio?`、`volume_ratio?`、`pitch_ratio?` |
| `get_video_generation_status` | 查询视频生成状态 | `video_id` |
| `get_tts_languages` | 查询 `language` 支持的语种 | - |

声音模型说明：

- `create_speaker` 默认使用最新的 `V3.0` 声音模型（灵动版，表现力最好）；需要旧模型时传 `model="V2.0"` 或 `model="V1.0"`。
- `language`（如 `en`、`zh`、`yue`、`ja`，完整列表见 `get_tts_languages`）和 `emotion`（`happy`、`sad`、`angry`、`fearful`、`disgusted`、`surprised`、`calm`，以及仅 V2.0 支持的 `fluent`）仅对 V2.0 / V3.0 音色生效，V1.0 音色会忽略；V3.0 不支持的语种按自动识别处理。
- `speed_ratio`（0.1–2.0）、`volume_ratio`（0.1–10.0）、`pitch_ratio`（0.1–2.0）所有音色都支持，1.0 为正常。
- V2.0 / V3.0 克隆消耗的算力高于 V1.0；`text_to_speech` 按音频时长扣算力。
- `text_to_speech` 把 mp3 写到 `output_path`（文件或目录；相对路径相对 `SHILIU_OUTPUT_DIR`，未设置时为 `~/Desktop`），返回 `file_path` 和 `length`（秒）。

成功返回统一使用 `code = 0`，并包含 `remaining_credits`、`avatars`、`speakers`、`video_id`、`progress`、`status`、`title`、`video_url` 等字段。

---

### 故障排除

- API Key 错误
  - 检查 `.env` 或环境变量 `SHILIU_API_KEY`

- 网络问题
  - 确认可访问 `https://api.16ai.chat`

- 依赖问题
  - 使用 `uv sync` 或 `pip install -e .` 重新安装

---

### 开发者说明

- 代码入口：`server.py`（参数 `--api-key`、`--host`、`--port`、`--reload`）
- 主要类与模型在 `api_client.py`
- 打包与入口脚本在 `pyproject.toml` 中定义

---

### 免责声明

本项目对接石榴 API，请确保你拥有相应使用权限并遵循服务方条款。


