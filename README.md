[English](README.md) | [中文](README.zh-CN.md)

<p align="center">
  <img src="shiliu_logo.png" alt="ShiLiu Digital Human" width="320" />
</p>

### ShiLiu MCP Server — Digital Human, Voice Cloning and Video Generation

An MCP server for the ShiLiu API that brings digital human (avatar) creation, voice cloning, and video generation into any MCP‑compatible client (e.g., Claude Desktop, Cline, OpenAI Agents). It exposes a focused set of tools over stdio for managing credits, listing avatars and speakers, creating avatars from image/video URLs, generating videos by text, and polling generation status.

- Features:
  - Retrieve remaining credits of your account
  - List avatars and speakers
  - Create avatar from an image URL
  - Create avatar from a video URL
  - Clone a voice (speaker) from an audio URL, with the voice model V3.0 (default) / V2.0 / V1.0
  - Text-to-speech with your speakers, saved as a local mp3
  - Create video by text using selected avatar and speaker
  - Voice controls: speed / volume / pitch, plus language and emotion (V2.0 / V3.0 voices)
  - Query generation status for avatars, speakers and videos

---

### Requirements

- Python >= 3.10
- A ShiLiu API Key (`SHILIU_API_KEY`)
- Optional: `uv` for dependency management

---

### Installation

```bash
# Recommended with uv
uv sync

# Or standard pip (editable install if you plan to develop)
pip install -e .
```

> Users in mainland China can clone from the Gitee mirror (`https://gitee.com/shiliu-ai/ShiLiu-MCP.git`) and follow the mirror-accelerated install steps in [README.zh-CN.md](README.zh-CN.md).

---

### Configuration

Copy `.env.example` to `.env` in the project root, or export environment variables:

```bash
# Required
SHILIU_API_KEY=your_api_key_here

# Optional: where text_to_speech saves mp3 files (default: ~/Desktop, or home if it does not exist)
SHILIU_OUTPUT_DIR=~/Desktop/shiliu

# Optional (not strictly required by current server run mode)
MCP_HOST=127.0.0.1
MCP_PORT=8000
```

Get an API Key at `https://shiliu.chat` (Contact us).

---

### Run Locally

You can run the server directly or via the installed console script.

```bash
# Option 1: run from source
python server.py --api-key YOUR_API_KEY

# Option 2: via entrypoint (available after install)
shiliu-mcp --api-key YOUR_API_KEY

# Option 3: via uv
uv run --no-sync shiliu-mcp --api-key YOUR_API_KEY
```

Notes:
- The server uses the MCP FastMCP runtime and is intended to be launched by an MCP client (stdio-based).
- If `--api-key` is omitted, ensure `SHILIU_API_KEY` is set in environment or `.env`.

---

### Use with MCP Clients

Example for Claude Desktop (adjust paths/commands as needed):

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

If installed with an executable command (`shiliu-mcp`):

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

### Available Tools

| Tool | Description | Params |
| --- | --- | --- |
| `get_remaining_credits` | Get remaining credits | - |
| `redeem_code` | Redeem a code into the account that owns the API key | `code` |
| `get_avatar_list` | List available avatars | - |
| `create_avatar_by_image` | Create avatar by image URL | `image_url`, `title?` |
| `create_avatar_by_video` | Create avatar by video URL | `video_url`, `title?` |
| `get_avatar_generation_status` | Query avatar generation status | `avatar_id` |
| `get_speaker_list` | List available speakers | - |
| `create_speaker` | Clone a new speaker (voice) from an audio URL | `audio_url`, `title?`, `model?` (`V3.0` default / `V2.0` / `V1.0`) |
| `get_speaker_generation_status` | Query speaker generation status | `speaker_id` |
| `text_to_speech` | Synthesize speech and save it as a local mp3 | `speaker_id`, `text`, `output_path?`, `language?`, `emotion?`, `speed_ratio?`, `volume_ratio?`, `pitch_ratio?` |
| `create_video_by_text` | Create video by text | `avatar_id`, `speaker_id`, `text`, `title?`, `language?`, `emotion?`, `speed_ratio?`, `volume_ratio?`, `pitch_ratio?` |
| `get_video_generation_status` | Query video generation status | `video_id` |
| `get_tts_languages` | List languages accepted by `language` | - |

Voice models:

- `create_speaker` uses `V3.0`, the newest and most expressive voice model, by default. Pass `model="V2.0"` or `model="V1.0"` for older models.
- `language` (e.g. `en`, `zh`, `yue`, `ja`; full list via `get_tts_languages`) and `emotion` (`happy`, `sad`, `angry`, `fearful`, `disgusted`, `surprised`, `calm`, and `fluent` for V2.0 only) only take effect for V2.0 / V3.0 speakers. V1.0 speakers ignore them. For V3.0, unsupported languages fall back to auto-detection.
- `speed_ratio` (0.1–2.0), `volume_ratio` (0.1–10.0) and `pitch_ratio` (0.1–2.0) work for all speakers; 1.0 is normal.
- Cloning with V2.0 / V3.0 costs more credits than V1.0. `text_to_speech` consumes credits by audio length.
- `text_to_speech` writes the mp3 to `output_path` (file or directory; relative paths resolve under `SHILIU_OUTPUT_DIR`), and returns `file_path` and `length` in seconds.

Success responses use `code = 0` and include relevant fields such as `remaining_credits`, `avatars`, `speakers`, `video_id`, `progress`, `status`, `title`, `video_url`, etc.

---

### Troubleshooting

- API Key errors
  - Ensure `.env` is present or `SHILIU_API_KEY` is exported

- Network issues
  - Verify connectivity to `https://api.16ai.chat`

- Dependency issues
  - Re-install with `uv sync` or `pip install -e .`

---

### Development Notes

- Code entry point: `server.py` (CLI parses `--api-key`, `--host`, `--port`, `--reload`)
- Main classes and models are in `api_client.py`
- Packaging metadata is defined in `pyproject.toml`

---

### Disclaimer

This project interfaces with the ShiLiu API. Please ensure you have the right to use the API and comply with the API provider's terms.

