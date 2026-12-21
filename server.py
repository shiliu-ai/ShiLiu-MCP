"""ShiLiu MCP server module for providing MCP tools for the ShiLiu API."""

import argparse
import os
import sys
from typing import Annotated, Literal, Optional

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from pydantic import Field

from api_client import (
    ShiLiuApiClient,
    MCPGetCreditsResponse,
    MCPRedeemResponse,
    MCPAvatarCreateResponse,
    MCPAvatarQueryResponse,
    MCPAvatarListResponse,
    MCPSpeakerCreateResponse,
    MCPSpeakerQueryResponse,
    MCPSpeakerListResponse,
    MCPVideoCreateResponse,
    MCPVideoQueryResponse,
    MCPTTSLanguagesResponse,
    MCPTTSResponse,
)

# Voice model versions accepted by speaker/create.
# V3.0 is the newest model (灵动版); V2.0 and V3.0 support `language` and `emotion` at synthesis time.
SpeakerModel = Literal["V1.0", "V2.0", "V3.0"]

# Default voice model for new clones: V3.0 (newest).
DEFAULT_SPEAKER_MODEL: SpeakerModel = "V3.0"

# Emotions accepted by V2.0 / V3.0 speakers; other versions ignore them.
# "fluent" is V2.0-only: V3.0 has no matching emotion and synthesizes without one.
Emotion = Literal["happy", "sad", "angry", "fearful", "disgusted", "surprised", "calm", "fluent"]

# Shared optional voice parameters (ranges follow the ShiLiu API; 1.0 = normal).
Language = Annotated[
    Optional[str],
    Field(description="Speech language code, e.g. 'en', 'zh', 'yue', 'ja' (see get_tts_languages). "
                      "Omit for auto-detect. V2.0 / V3.0 speakers only."),
]
EmotionParam = Annotated[
    Optional[Emotion],
    Field(description="Emotional tone. V2.0 / V3.0 speakers only; 'fluent' is V2.0 only."),
]
SpeedRatio = Annotated[
    Optional[float], Field(ge=0.1, le=2.0, description="Speaking speed, 0.1-2.0, 1.0 = normal.")
]
VolumeRatio = Annotated[
    Optional[float], Field(ge=0.1, le=10.0, description="Volume, 0.1-10.0, 1.0 = normal.")
]
PitchRatio = Annotated[
    Optional[float], Field(ge=0.1, le=2.0, description="Pitch, 0.1-2.0, 1.0 = normal.")
]

# Load environment variables
load_dotenv()

# Create MCP server instance
mcp = FastMCP("ShiLiu MCP")
api_client = None


# Function to get or create API client
async def get_api_client() -> ShiLiuApiClient:
    """Get the API client, creating it if necessary."""
    global api_client

    # If we already have a client, return it
    if api_client is not None:
        return api_client

    # Otherwise, get the API key and create a new client
    api_key = os.getenv("SHILIU_API_KEY")

    if not api_key:
        raise ValueError("SHILIU_API_KEY environment variable not set.")

    # Create and store the client
    api_client = ShiLiuApiClient(api_key)
    return api_client


########################
# MCP Tool Definitions #
########################


@mcp.tool(
    name="get_remaining_credits",
    description="Retrieves the remaining credits in shiliu account.",
)
async def get_remaining_credits() -> MCPGetCreditsResponse:
    """Get the remaining quota for the user via ShiLiu API."""
    try:
        client = await get_api_client()
        return await client.get_remaining_credits()
    except Exception as e:
        return MCPGetCreditsResponse(code=-1, msg=str(e))


@mcp.tool(
    name="redeem_code",
    description="Redeem a ShiLiu code and add its credits, avatar seats and voice clones to the account "
                "that owns the API key. Each code can only be redeemed once per account and cannot be undone. "
                "Only use a code the user has provided, and do not guess or retry codes.",
)
async def redeem_code(
    code: Annotated[str, Field(min_length=1, description="The redemption code provided by the user.")],
) -> MCPRedeemResponse:
    """Redeem a code via ShiLiu API."""
    try:
        client = await get_api_client()
        return await client.redeem_code(code)
    except Exception as e:
        return MCPRedeemResponse(code=-1, msg=str(e))


@mcp.tool(
    name="create_avatar_by_image",
    description="Creates a avatar based on the user's image url, implemented through the ShiLiu API. Requires image_url. Title is optional. The avatar will be generated in the background and can be viewed later by user via query the avatar status or visit https://16ai.vip. Website Chinese name: 石榴数字人",
)
async def create_avatar_by_image(image_url: str, title: str = None) -> MCPAvatarCreateResponse:
    """Create a new avatar via ShiLiu API."""
    try:
        client = await get_api_client()
        return await client.create_avatar_by_image(image_url, title)
    except Exception as e:
        return MCPAvatarCreateResponse(code=-1, msg=str(e))


@mcp.tool(
    name="create_avatar_by_video",
    description=(
        "Creates an avatar (digital human) from a video URL via the ShiLiu API. "
        "Requires video_url. Title is optional. The avatar will be generated in the background; "
        "query status later or visit https://16ai.vip. Website Chinese name: 石榴数字人"
    ),
)
async def create_avatar_by_video(video_url: str, title: str = None) -> MCPAvatarCreateResponse:
    """Create a new avatar by video via ShiLiu API."""
    try:
        client = await get_api_client()
        return await client.create_avatar_by_video(video_url, title)
    except Exception as e:
        return MCPAvatarCreateResponse(code=-1, msg=str(e))

@mcp.tool(
    name="get_avatar_generation_status",
    description="Retrieves the status of a avatar generated via the ShiLiu API. "
                "Returns progress, status, title. "
                "Avatar status may take several minutes depending on queue time. "
                "If avatar is not yet complete, status can be checked again later or viewed via https://16ai.vip. "
                "Website Chinese name: 石榴数字人",
)
async def get_avatar_generation_status(avatar_id: int) -> MCPAvatarQueryResponse:
    """Get the status of a avatar generation via ShiLiu API."""
    try:
        client = await get_api_client()
        return await client.get_avatar_generation_status(avatar_id)
    except Exception as e:
        return MCPAvatarQueryResponse(code=-1, msg=str(e))


@mcp.tool(
    name="get_avatar_list",
    description="Retrieves a list of available avatars (digital humans) from the ShiLiu API.",
)
async def get_avatar_list() -> MCPAvatarListResponse:
    """Get the list of available avatars via ShiLiu API."""
    try:
        client = await get_api_client()
        return await client.get_avatar_list()
    except Exception as e:
        return MCPAvatarListResponse(code=-1, msg=str(e))


@mcp.tool(
    name="get_speaker_list",
    description="Retrieves a list of available speakers (voices) from the ShiLiu API.",
)
async def get_speaker_list() -> MCPSpeakerListResponse:
    """Get the list of available speakers via ShiLiu API."""
    try:
        client = await get_api_client()
        return await client.get_speaker_list()
    except Exception as e:
        return MCPSpeakerListResponse(code=-1, msg=str(e))


@mcp.tool(
    name="create_speaker",
    description=(
        "Clones a new speaker (voice) from an audio URL using the ShiLiu API. Requires audio_url "
        "(a publicly accessible audio file of the target voice). Title is optional (max 20 chars). "
        "model selects the voice model version: 'V3.0' (default; newest and most expressive), 'V2.0', "
        "or 'V1.0' (legacy). V2.0 and V3.0 voices support the language and emotion options of "
        "text_to_speech and create_video_by_text. Cloning costs credits; V2.0/V3.0 cost more than V1.0. "
        "The speaker will be generated in the background; query status later via get_speaker_generation_status."
    ),
)
async def create_speaker(
    audio_url: str, title: Optional[str] = None, model: SpeakerModel = DEFAULT_SPEAKER_MODEL
) -> MCPSpeakerCreateResponse:
    """Create a new speaker via ShiLiu API."""
    try:
        client = await get_api_client()
        return await client.create_speaker(audio_url, title, model)
    except Exception as e:
        return MCPSpeakerCreateResponse(code=-1, msg=str(e))


@mcp.tool(
    name="get_speaker_generation_status",
    description=(
        "Retrieves the status of a speaker (voice) generated via the ShiLiu API. "
        "Returns progress, status, title."
    ),
)
async def get_speaker_generation_status(speaker_id: int) -> MCPSpeakerQueryResponse:
    """Get the status of a speaker generation via ShiLiu API."""
    try:
        client = await get_api_client()
        return await client.get_speaker_generation_status(speaker_id)
    except Exception as e:
        return MCPSpeakerQueryResponse(code=-1, msg=str(e))


@mcp.tool(
    name="get_video_generation_status",
    description="Retrieves the status of a video generated via the ShiLiu API. "
                "Returns progress, status, title, and video download URL (when completed). "
                "Video status may take several minutes depending on length of video and queue time. "
                "If video is completed, the download link (video_url) also needs to be provided to the user. "
                "If video is not yet complete, status can be checked again later or viewed via https://16ai.vip. "
                "Website Chinese name: 石榴数字人",
)
async def get_video_generation_status(video_id: int) -> MCPVideoQueryResponse:
    """Get the status of a video generation via ShiLiu API."""
    try:
        client = await get_api_client()
        return await client.get_video_generation_status(video_id)
    except Exception as e:
        return MCPVideoQueryResponse(code=-1, msg=str(e))


@mcp.tool(
    name="create_video_by_text",
    description=(
        "Creates a new video by text using the ShiLiu API. Requires avatar_id, speaker_id, and text. "
        "Title is optional. Optional voice controls: speed_ratio, volume_ratio, pitch_ratio (1.0 = normal), "
        "and language (a code such as 'en', 'zh', 'yue', 'ja'; see get_tts_languages; omit for auto-detect) "
        "and emotion, which only take effect when the speaker was created with model V2.0 or V3.0 "
        "(ignored for V1.0 speakers). "
        "The video will be generated in the background and can be viewed later by user "
        "via querying the video status or visiting https://16ai.vip. Website Chinese name: 石榴数字人"
    ),
)
async def create_video_by_text(
    avatar_id: int,
    speaker_id: int,
    text: str,
    title: Optional[str] = None,
    language: Language = None,
    emotion: EmotionParam = None,
    speed_ratio: SpeedRatio = None,
    volume_ratio: VolumeRatio = None,
    pitch_ratio: PitchRatio = None,
) -> MCPVideoCreateResponse:
    """Create a new video via ShiLiu API."""
    try:
        client = await get_api_client()
        return await client.create_video_by_text(
            avatar_id, speaker_id, text, title, language, emotion, speed_ratio, volume_ratio, pitch_ratio
        )
    except Exception as e:
        return MCPVideoCreateResponse(code=-1, msg=str(e))


@mcp.tool(
    name="get_tts_languages",
    description=(
        "Lists the speech languages that can be passed as `language` to text_to_speech and create_video_by_text. "
        "Only V2.0 and V3.0 speakers honor the language option; for V3.0, unsupported languages fall back "
        "to auto-detection. Returns code, Chinese name and English name for each language."
    ),
)
async def get_tts_languages() -> MCPTTSLanguagesResponse:
    """Get the supported TTS languages via ShiLiu API."""
    try:
        client = await get_api_client()
        return await client.get_tts_languages()
    except Exception as e:
        return MCPTTSLanguagesResponse(code=-1, msg=str(e))


@mcp.tool(
    name="text_to_speech",
    description=(
        "Synthesizes speech (text-to-speech) from text with one of the user's speakers (voices) via the ShiLiu API, "
        "and saves the result as an mp3 file on the local machine. Requires speaker_id (from get_speaker_list) and text. "
        "output_path is optional: a file path or a directory; relative paths and the default location resolve to "
        "$SHILIU_OUTPUT_DIR, or ~/Desktop if unset. Optional voice controls: speed_ratio, volume_ratio, pitch_ratio "
        "(1.0 = normal), and language / emotion, which only take effect for V2.0 and V3.0 speakers. "
        "Consumes credits by audio length. Returns file_path and length (seconds); tell the user where the file was saved."
    ),
)
async def text_to_speech(
    speaker_id: int,
    text: str,
    output_path: Optional[str] = None,
    language: Language = None,
    emotion: EmotionParam = None,
    speed_ratio: SpeedRatio = None,
    volume_ratio: VolumeRatio = None,
    pitch_ratio: PitchRatio = None,
) -> MCPTTSResponse:
    """Synthesize speech via ShiLiu API and save it as mp3."""
    try:
        client = await get_api_client()
        return await client.text_to_speech(
            speaker_id, text, output_path, language, emotion, speed_ratio, volume_ratio, pitch_ratio
        )
    except Exception as e:
        return MCPTTSResponse(code=-1, msg=str(e))


def parse_args():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description="ShiLiu MCP Server")
    parser.add_argument(
        "--api-key",
        help=(
            "ShiLiu API key. Alternatively, set SHILIU_API_KEY environment variable."
        ),
    )
    parser.add_argument(
        "--host", default="127.0.0.1", help="Host to bind the server to."
    )
    parser.add_argument(
        "--port", type=int, default=8000, help="Port to bind the server to."
    )
    parser.add_argument(
        "--reload",
        action="store_true",
        help="Enable auto-reload for development.",
    )
    return parser.parse_args()


def main():
    """Run the MCP server."""
    args = parse_args()

    # Check if API key is provided or in environment
    if args.api_key:
        os.environ["SHILIU_API_KEY"] = args.api_key

    # Verify API key is set
    if not os.getenv("SHILIU_API_KEY"):
        print("ERROR: ShiLiu API key not provided.")
        print(
            "Please set it using --api-key or the SHILIU_API_KEY environment variable."
        )
        sys.exit(1)

    mcp.run()


if __name__ == "__main__":
    main()