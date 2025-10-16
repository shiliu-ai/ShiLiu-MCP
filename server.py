"""ShiLiu MCP server module for providing MCP tools for the ShiLiu API."""

import argparse
import os
import sys

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from api_client import (
    ShiLiuApiClient,
    MCPGetCreditsResponse,
    MCPAvatarCreateResponse,
    MCPAvatarQueryResponse,
    MCPAvatarListResponse,
    MCPSpeakerCreateResponse,
    MCPSpeakerQueryResponse,
    MCPSpeakerListResponse,
    MCPVideoCreateResponse,
    MCPVideoQueryResponse,
)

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
        "Creates a new speaker (voice) using the ShiLiu API. Title is optional. "
        "The speaker will be generated in the background; query status later."
    ),
)
async def create_speaker(title: str = None) -> MCPSpeakerCreateResponse:
    """Create a new speaker via ShiLiu API."""
    try:
        client = await get_api_client()
        return await client.create_speaker(title)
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
        "Title is optional. The video will be generated in the background and can be viewed later by user "
        "via querying the video status or visiting https://16ai.vip. Website Chinese name: 石榴数字人"
    ),
)
async def create_video_by_text(avatar_id: int, speaker_id: int, text: str, title: str = None) -> MCPVideoCreateResponse:
    """Create a new video via ShiLiu API."""
    try:
        client = await get_api_client()
        return await client.create_video_by_text(avatar_id, speaker_id, text, title)
    except Exception as e:
        return MCPVideoCreateResponse(code=-1, msg=str(e))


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