"""ShiLiu API client module for interacting with the ShiLiu API."""

import base64
import importlib.metadata
import os
import re
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, TypeVar, Generic

import httpx
from pydantic import BaseModel, Field, HttpUrl

#######################
#  ShiLiu API Models  #
#######################

T = TypeVar('T')

# Common base response model
class BaseShiLiuResponse(BaseModel):
    """Base response model for ShiLiu API"""
    code: int
    msg: str

# User quota models
class QuotaDetails(BaseModel):
    availableAvatar: int
    availableSpeaker: int
    validPoint: int
    validToTime: str


class QuotaResponse(BaseShiLiuResponse):
    data: Optional[QuotaDetails] = None


# Redeem models
class RedeemData(BaseModel):
    point: int
    countOfVideoModel: int = 0
    countOfAudioModel: int = 0


class RedeemResponse(BaseShiLiuResponse):
    data: Optional[RedeemData] = None


# Avatar models
class Avatar(BaseModel):
    avatarId: int
    title: Optional[str] = None


class AvatarListResponse(BaseShiLiuResponse):
    data: Optional[List[Avatar]] = None

class AvatarCreateResponse(BaseShiLiuResponse):
    data: Optional[Avatar] = None

class AvatarStatusData(BaseModel):
    progress: int
    status: str
    title: str

class AvatarQueryResponse(BaseShiLiuResponse):
    data: Optional[AvatarStatusData] = None


# Speaker models
class Speaker(BaseModel):
    speakerId: int
    title: Optional[str] = None
    
class SpeakerListResponse(BaseShiLiuResponse):
    data: Optional[List[Speaker]] = None

class SpeakerCreateResponse(BaseShiLiuResponse):
    data: Optional[Speaker] = None

class SpeakerStatusData(BaseModel):
    progress: int
    status: str
    title: str

class SpeakerQueryResponse(BaseShiLiuResponse):
    data: Optional[SpeakerStatusData] = None


# Video models
class Video(BaseModel):
    videoId: int
    length: int

class VideoCreateResponse(BaseShiLiuResponse):
    data: Optional[Video] = None

class VideoStatusData(BaseModel):
    progress: int
    status: str
    title: str
    videoUrl: str

class VideoQueryResponse(BaseShiLiuResponse):
    data: Optional[VideoStatusData] = None


# TTS language models
class TTSLanguage(BaseModel):
    code: str
    name: str
    nameEn: str

class TTSLanguagesData(BaseModel):
    list: List[TTSLanguage]
    total: int
    note: Optional[str] = None

class TTSLanguagesResponse(BaseShiLiuResponse):
    data: Optional[TTSLanguagesData] = None


# TTS models
class TTSData(BaseModel):
    audio: str  # base64-encoded mp3
    length: int  # milliseconds

class TTSResponse(BaseShiLiuResponse):
    data: Optional[TTSData] = None


########################
# MCP Response Models  #
########################

# Assets
class MCPGetCreditsResponse(BaseShiLiuResponse):
    remaining_credits: Optional[int] = None

class MCPRedeemResponse(BaseShiLiuResponse):
    credits: Optional[int] = None
    avatar_seats: Optional[int] = None
    voice_clones: Optional[int] = None

# Avatar
class MCPAvatarCreateResponse(BaseShiLiuResponse):
    avatar_id: Optional[int] = None

class MCPAvatarQueryResponse(BaseShiLiuResponse):
    progress: Optional[int] = None
    status: Optional[str] = None
    title: Optional[str] = None

class MCPAvatarListResponse(BaseShiLiuResponse):
    avatars: Optional[List[Dict[str, Any]]] = None

# Speaker
class MCPSpeakerCreateResponse(BaseShiLiuResponse):
    speaker_id: Optional[int] = None

class MCPSpeakerQueryResponse(BaseShiLiuResponse):
    progress: Optional[int] = None
    status: Optional[str] = None
    title: Optional[str] = None

class MCPSpeakerListResponse(BaseShiLiuResponse):
    speakers: Optional[List[Dict[str, Any]]] = None


# Video
class MCPVideoCreateResponse(BaseShiLiuResponse):
    video_id: Optional[int] = None
    length: Optional[float] = None

class MCPVideoQueryResponse(BaseShiLiuResponse):
    progress: Optional[int] = None
    status: Optional[str] = None
    title: Optional[str] = None
    video_url: Optional[str] = None


# TTS languages
class MCPTTSLanguagesResponse(BaseShiLiuResponse):
    languages: Optional[List[Dict[str, Any]]] = None
    note: Optional[str] = None

class MCPTTSResponse(BaseShiLiuResponse):
    file_path: Optional[str] = None
    length: Optional[float] = None  # seconds


def _voice_options(
    language: Optional[str],
    emotion: Optional[str],
    speed_ratio: Optional[float],
    volume_ratio: Optional[float],
    pitch_ratio: Optional[float],
) -> Dict[str, Any]:
    """Optional voice fields shared by speaker/tts and video/createByText (only set ones are sent)."""
    out: Dict[str, Any] = {}
    if language:
        out["language"] = language
    if emotion:
        out["emotion"] = emotion
    if speed_ratio is not None:
        out["speedRatio"] = speed_ratio
    if volume_ratio is not None:
        out["volumeRatio"] = volume_ratio
    if pitch_ratio is not None:
        out["pitchRatio"] = pitch_ratio
    return out


def default_output_dir() -> Path:
    """Where generated audio is saved: $SHILIU_OUTPUT_DIR, else ~/Desktop, else home."""
    env = os.getenv("SHILIU_OUTPUT_DIR")
    if env:
        return Path(env).expanduser()
    desktop = Path.home() / "Desktop"
    return desktop if desktop.is_dir() else Path.home()


def resolve_output_path(output_path: Optional[str], speaker_id: int) -> Path:
    """Resolve the mp3 path to write. A directory (or empty) gets an auto-generated file name."""
    name = f"shiliu_tts_{speaker_id}_{time.strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}.mp3"
    if not output_path:
        return default_output_dir() / name
    p = Path(output_path).expanduser()
    if not p.is_absolute():
        p = default_output_dir() / p
    if p.is_dir() or output_path.endswith(("/", os.sep)):
        return p / name
    if p.suffix.lower() != ".mp3":
        p = p.with_suffix(p.suffix + ".mp3") if p.suffix else p.with_suffix(".mp3")
    return p


# ShiLiu API Client Class
class ShiLiuApiClient:
    """Client for interacting with the ShiLiu API."""

    def __init__(self, api_key: str):
        """Initialize the API client with the API key."""
        self.api_key = api_key

        # Set version for user agent
        try:
            self.version = importlib.metadata.version("shiliu-mcp")
        except importlib.metadata.PackageNotFoundError:
            self.version = "unknown"

        self.user_agent = f"shiliu-mcp/{self.version}"
        self.base_url = "https://api.16ai.chat/api/v1"
        self._client = httpx.AsyncClient()

    async def close(self):
        """Close the underlying HTTP client."""
        await self._client.aclose()

    def _get_headers(self) -> Dict[str, str]:
        """Return the headers needed for API requests."""
        return {
            "Accept": "application/json",
            "Authorization": f"Bearer {self.api_key}",
            "User-Agent": self.user_agent,
        }

    async def _make_request(
        self, endpoint: str, method: str = "POST", data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Make a request to the specified API endpoint.

        Args:
            endpoint: The API endpoint to call (without the base URL)
            method: HTTP method to use (GET or POST)
            data: JSON payload for POST requests

        Returns:
            The JSON response from the API

        Raises:
            httpx.RequestError: If there's a network-related error
            httpx.HTTPStatusError: If the API returns an error status code
            Exception: For any other unexpected errors
        """
        url = f"{self.base_url}/{endpoint}"
        headers = self._get_headers()

        if method.upper() == "GET":
            response = await self._client.get(url, headers=headers)
        elif method.upper() == "POST":
            headers["Content-Type"] = "application/json"
            headers["Authorization"] = f"Bearer {self.api_key}"
            response = await self._client.post(url, headers=headers, json=data)
        else:
            raise ValueError(f"Unsupported HTTP method: {method}")

        response.raise_for_status()  # Raises if status code is 4xx or 5xx
        return response.json()

    async def _handle_api_request(
        self,
        api_call,
        response_model_class,
        mcp_response_class,
        error_msg: str,
        **kwargs,
    ):
        """
        Args:
            api_call: API calling function
            response_model_class: Pydantic model class, used to validate API response
            mcp_response_class: Pydantic model class, used to validate MCP response
            error_msg: validate error msg when failed to call API
            **kwargs: extra args

        Returns:
            MCP response object
        """
        try:
            result = await api_call()

            validated_response = response_model_class.model_validate(result)

            if validated_response.code == 0:
                if validated_response.data:
                    # success
                    return self._transform_to_mcp_response(
                        validated_response.data, mcp_response_class, **kwargs
                    )
                else:
                    # success but no data
                    return mcp_response_class(code=0, msg="Success but no data")
            else:
                # API return error
                error_message = validated_response.msg or error_msg
                return mcp_response_class(code=validated_response.code, msg=error_message)

        except httpx.RequestError as exc:
            return mcp_response_class(code=-1, msg=f"HTTP Request failed: {exc}")
        except httpx.HTTPStatusError as exc:
            return mcp_response_class(
                code=-1, msg=f"HTTP Error: {exc.response.status_code} - {exc.response.text}"
            )
        except Exception as e:
            return mcp_response_class(code=-1, msg=f"An unexpected error occurred: {e}")

    def _transform_to_mcp_response(self, data, mcp_response_class, **kwargs):
        """Transform API response data to MCP response format.

        Args:
            data: The API response data
            mcp_response_class: The MCP response class to instantiate
            **kwargs: Additional parameters for the response

        Returns:
            An instance of the MCP response class
        """
        if "transform_func" in kwargs:
            transform_func = kwargs.pop("transform_func")
            return transform_func(data, mcp_response_class)

        # Apply lambda functions to data if provided or use direct values
        processed_kwargs = {"code": 0, "msg": ""}  
        for key, value in kwargs.items():
            if callable(value):
                processed_kwargs[key] = value(data)
            else:
                processed_kwargs[key] = value

        return mcp_response_class(**processed_kwargs)

    # Assets
    async def get_remaining_credits(self) -> MCPGetCreditsResponse:
        """Get the remaining credits from the API."""

        async def api_call():
            return await self._make_request("asset/get", method="POST")

        def transform_data(data, mcp_class):
            return mcp_class(code=0, msg="", remaining_credits=data.validPoint)

        return await self._handle_api_request(
            api_call=api_call,
            response_model_class=QuotaResponse,
            mcp_response_class=MCPGetCreditsResponse,
            error_msg="No quota information found.",
            transform_func=transform_data,
        )

    async def redeem_code(self, code: str) -> MCPRedeemResponse:
        """Redeem a code into the account that owns the API key."""

        async def api_call():
            return await self._make_request("asset/redeem", method="POST", data={"redeemCode": code.strip()})

        def transform_data(data, mcp_class):
            return mcp_class(
                code=0,
                msg="",
                credits=data.point,
                avatar_seats=data.countOfVideoModel,
                voice_clones=data.countOfAudioModel,
            )

        return await self._handle_api_request(
            api_call=api_call,
            response_model_class=RedeemResponse,
            mcp_response_class=MCPRedeemResponse,
            error_msg="Failed to redeem the code.",
            transform_func=transform_data,
        )

    # Avatar
    async def create_avatar_by_image(self, image_url: str, title: Optional[str] = None) -> MCPAvatarCreateResponse:
        """Create a new avatar by image, using the ShiLiu API."""

        async def api_call():
            request_data = {
                "imageUrl": image_url
            }
            if title is not None:
                request_data["title"] = title
            
            return await self._make_request("avatar/createByImage", method="POST", data=request_data)

        def transform_data(data, mcp_class):
            return mcp_class(
                code=0, 
                msg="", 
                avatar_id=data.avatarId,
            )

        return await self._handle_api_request(
            api_call=api_call,
            response_model_class=AvatarCreateResponse,
            mcp_response_class=MCPAvatarCreateResponse,
            error_msg="Avatar creation failed.",
            transform_func=transform_data,
        )

    async def create_avatar_by_video(self, video_url: str, title: Optional[str] = None) -> MCPAvatarCreateResponse:
        """Create a new avatar by video, using the ShiLiu API."""

        async def api_call():
            request_data = {
                "videoUrl": video_url
            }
            if title is not None:
                request_data["title"] = title
            
            return await self._make_request("avatar/create", method="POST", data=request_data)

        def transform_data(data, mcp_class):
            return mcp_class(
                code=0, 
                msg="", 
                avatar_id=data.avatarId,
            )

        return await self._handle_api_request(
            api_call=api_call,
            response_model_class=AvatarCreateResponse,
            mcp_response_class=MCPAvatarCreateResponse,
            error_msg="Avatar creation failed.",
            transform_func=transform_data,
        )
        
    async def get_avatar_generation_status(self, avatar_id: int) -> MCPAvatarQueryResponse:
        """Get the status of a video generation from the API."""

        async def api_call():
            return await self._make_request("avatar/status", method="POST", data={"avatarId": avatar_id})

        def transform_data(data, mcp_class):
            return mcp_class(
                code=0, 
                msg="", 
                progress=data.progress,
                status=data.status,
                title=data.title,
            )

        return await self._handle_api_request(
            api_call=api_call,
            response_model_class=AvatarQueryResponse,
            mcp_response_class=MCPAvatarQueryResponse,
            error_msg="No avatar status found.",
            transform_func=transform_data,
        )

    async def get_avatar_list(self) -> MCPAvatarListResponse:
        """Get the list of available avatars from the API."""

        async def api_call():
            return await self._make_request("avatar/list", method="POST")

        def transform_data(data, mcp_class):
            avatar_dicts = [{"avatarId": avatar.avatarId, "title": avatar.title} for avatar in data]
            return mcp_class(code=0, msg="", avatars=avatar_dicts)

        return await self._handle_api_request(
            api_call=api_call,
            response_model_class=AvatarListResponse,
            mcp_response_class=MCPAvatarListResponse,
            error_msg="No avatars found.",
            transform_func=transform_data,
        )
    
    # Speaker
    async def create_speaker(
        self, audio_url: str, title: Optional[str] = None, model: Optional[str] = None
    ) -> MCPSpeakerCreateResponse:
        """Create a new speaker (voice clone) from an audio URL using the ShiLiu API.

        model: voice model version, "V1.0" / "V2.0" / "V3.0". None lets the server pick its default (V1.0).
        """

        async def api_call():
            request_data = {"audioUrl": audio_url}
            if title is not None:
                request_data["title"] = title
            if model is not None:
                request_data["model"] = model

            return await self._make_request("speaker/create", method="POST", data=request_data)

        def transform_data(data, mcp_class):
            return mcp_class(
                code=0,
                msg="",
                speaker_id=data.speakerId,
            )

        return await self._handle_api_request(
            api_call=api_call,
            response_model_class=SpeakerCreateResponse,
            mcp_response_class=MCPSpeakerCreateResponse,
            error_msg="Speaker creation failed.",
            transform_func=transform_data,
        )

    async def get_speaker_generation_status(self, speaker_id: int) -> MCPSpeakerQueryResponse:
        """Get the status of a speaker generation from the API."""

        async def api_call():
            return await self._make_request("speaker/status", method="POST", data={"speakerId": speaker_id})

        def transform_data(data, mcp_class):
            return mcp_class(
                code=0,
                msg="",
                progress=data.progress,
                status=data.status,
                title=data.title,
            )

        return await self._handle_api_request(
            api_call=api_call,
            response_model_class=SpeakerQueryResponse,
            mcp_response_class=MCPSpeakerQueryResponse,
            error_msg="No speaker status found.",
            transform_func=transform_data,
        )

    async def get_speaker_list(self) -> MCPSpeakerListResponse:
        """Get the list of available speakers from the API."""

        async def api_call():
            return await self._make_request("speaker/list", method="POST")

        def transform_data(data, mcp_class):
            speaker_dicts = [{"title": speaker.title, "speakerId": speaker.speakerId} for speaker in data]
            return mcp_class(code=0, msg="", speakers=speaker_dicts)

        return await self._handle_api_request(
            api_call=api_call,
            response_model_class=SpeakerListResponse,
            mcp_response_class=MCPSpeakerListResponse,
            error_msg="No speakers found.",
            transform_func=transform_data,
        )
    
    # Video
    async def create_video_by_text(
        self,
        avatar_id: int,
        speaker_id: int,
        text: str,
        title: Optional[str] = None,
        language: Optional[str] = None,
        emotion: Optional[str] = None,
        speed_ratio: Optional[float] = None,
        volume_ratio: Optional[float] = None,
        pitch_ratio: Optional[float] = None,
    ) -> MCPVideoCreateResponse:
        """Create a new video based on text, which using the ShiLiu API.

        language / emotion only take effect for V2.0 and V3.0 speakers; other versions ignore them.
        """

        async def api_call():
            request_data = {
                "avatarId": avatar_id,
                "speakerId": speaker_id,
                "text": text
            }
            if title is not None:
                request_data["title"] = title
            request_data.update(_voice_options(language, emotion, speed_ratio, volume_ratio, pitch_ratio))
            
            return await self._make_request("video/createByText", method="POST", data=request_data)

        def transform_data(data, mcp_class):
            return mcp_class(
                code=0, 
                msg="", 
                video_id=data.videoId,
                length=data.length/1000
            )

        return await self._handle_api_request(
            api_call=api_call,
            response_model_class=VideoCreateResponse,
            mcp_response_class=MCPVideoCreateResponse,
            error_msg="Video creation failed.",
            transform_func=transform_data,
        )

    async def get_video_generation_status(self, video_id: int) -> MCPVideoQueryResponse:
        """Get the status of a video generation from the API."""

        async def api_call():
            return await self._make_request("video/status", method="POST", data={"videoId": video_id})

        def transform_data(data, mcp_class):
            return mcp_class(
                code=0, 
                msg="", 
                progress=data.progress,
                status=data.status,
                title=data.title,
                video_url=data.videoUrl
            )

        return await self._handle_api_request(
            api_call=api_call,
            response_model_class=VideoQueryResponse,
            mcp_response_class=MCPVideoQueryResponse,
            error_msg="No video status found.",
            transform_func=transform_data,
        )

 

    # TTS languages
    async def get_tts_languages(self) -> MCPTTSLanguagesResponse:
        """Get the languages supported by the `language` parameter (V2.0 / V3.0 speakers)."""

        async def api_call():
            return await self._make_request("speaker/languages", method="POST")

        def transform_data(data, mcp_class):
            languages = [{"code": l.code, "name": l.name, "nameEn": l.nameEn} for l in data.list]
            return mcp_class(code=0, msg="", languages=languages, note=data.note)

        return await self._handle_api_request(
            api_call=api_call,
            response_model_class=TTSLanguagesResponse,
            mcp_response_class=MCPTTSLanguagesResponse,
            error_msg="No languages found.",
            transform_func=transform_data,
        )

    # TTS
    async def text_to_speech(
        self,
        speaker_id: int,
        text: str,
        output_path: Optional[str] = None,
        language: Optional[str] = None,
        emotion: Optional[str] = None,
        speed_ratio: Optional[float] = None,
        volume_ratio: Optional[float] = None,
        pitch_ratio: Optional[float] = None,
    ) -> MCPTTSResponse:
        """Synthesize speech with a speaker and save the mp3 locally.

        The API returns the audio as base64; it is written to disk instead of being returned,
        so large audio never ends up in the model's context.
        """

        async def api_call():
            request_data = {"speakerId": speaker_id, "text": text}
            request_data.update(_voice_options(language, emotion, speed_ratio, volume_ratio, pitch_ratio))
            return await self._make_request("speaker/tts", method="POST", data=request_data)

        def transform_data(data, mcp_class):
            audio = base64.b64decode(data.audio)
            if not audio:
                return mcp_class(code=-1, msg="API returned empty audio.")
            path = resolve_output_path(output_path, speaker_id)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(audio)
            return mcp_class(code=0, msg="", file_path=str(path), length=data.length / 1000)

        return await self._handle_api_request(
            api_call=api_call,
            response_model_class=TTSResponse,
            mcp_response_class=MCPTTSResponse,
            error_msg="Speech synthesis failed.",
            transform_func=transform_data,
        )
