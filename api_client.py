"""ShiLiu API client module for interacting with the ShiLiu API."""

import importlib.metadata
from typing import Any, Dict, List, Optional, TypeVar, Generic

import httpx
from pydantic import BaseModel, Field, HttpUrl

#######################
#  ShiLiu API Models  #
#######################

# 定义泛型类型变量
T = TypeVar('T')

# Common base response model - 统一的API响应结构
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

class AvatarStatusQueryResponse(BaseShiLiuResponse):
    data: Optional[AvatarStatusData] = None


# Speaker models
class Speaker(BaseModel):
    title: str
    speakerId: int


class SpeakerListResponse(BaseShiLiuResponse):
    data: Optional[List[Speaker]] = None


# class AvatarsInGroupData(BaseModel):
#     avatar_list: List[Avatar]


# class AvatarsInGroupResponse(BaseShiLiuResponse):
#     data: Optional[AvatarsInGroupData] = None


# Video generation models
class Voice(BaseModel):
    type: str = "text"
    input_text: str
    voice_id: str


class VideoInput(BaseModel):
    avatar_id: int
    speaker_id : int
    text: str


class VideoCreateRequest(BaseModel):
    avatarId: int
    speakerId: int
    text: str
    title: Optional[str] = None


class VideoCreateData(BaseModel):
    videoId: int
    length: int


class VideoCreateResponse(BaseShiLiuResponse):
    data: Optional[VideoCreateData] = None


class VideoGenerateResponse(BaseShiLiuResponse):
    data: Optional[Dict[str, Any]] = None


# Video status models (new endpoint)
class VideoStatusData(BaseModel):
    progress: int
    status: str
    title: str
    videoUrl: str


class VideoStatusQueryResponse(BaseShiLiuResponse):
    data: Optional[VideoStatusData] = None


# Video status models
class VideoStatusError(BaseModel):
    code: Optional[int] = None
    detail: Optional[str] = None
    message: Optional[str] = None


# class VideoStatusData(BaseModel):
#     callback_id: Optional[str] = None
#     caption_url: Optional[str] = None
#     created_at: Optional[int] = None
#     duration: Optional[float] = None
#     error: Optional[VideoStatusError] = None
#     gif_url: Optional[str] = None
#     id: str
#     status: str  # Values: "waiting", "pending", "processing", "completed", "failed"
#     thumbnail_url: Optional[str] = None
#     video_url: Optional[str] = None
#     video_url_caption: Optional[str] = None


# class VideoStatusResponse(BaseModel):
#     code: int
#     data: VideoStatusData
#     message: str


########################
# MCP Response Models  #
########################


class MCPGetCreditsResponse(BaseShiLiuResponse):
    remaining_credits: Optional[int] = None

class MCPAvatarCreateResponse(BaseShiLiuResponse):
    avatar_id: Optional[int] = None

class MCPAvatarGenerationStatusResponse(BaseShiLiuResponse):
    progress: Optional[int] = None
    status: Optional[str] = None
    title: Optional[str] = None

class MCPVoicesResponse(BaseShiLiuResponse):
    voices: Optional[List[Dict[str, Any]]] = None


class MCPAvatarListResponse(BaseShiLiuResponse):
    avatars: Optional[List[Dict[str, Any]]] = None


class MCPSpeakerListResponse(BaseShiLiuResponse):
    speakers: Optional[List[Dict[str, Any]]] = None


class MCPVideoGenerateResponse(BaseShiLiuResponse):
    video_id: Optional[str] = None
    task_id: Optional[str] = None
    video_url: Optional[str] = None
    status: Optional[str] = None


class MCPVideoGenerationStatusResponse(BaseShiLiuResponse):
    progress: Optional[int] = None
    status: Optional[str] = None
    title: Optional[str] = None
    video_url: Optional[str] = None


class MCPVideoCreateResponse(BaseShiLiuResponse):
    video_id: Optional[int] = None
    length: Optional[float] = None


# class MCPVideoStatusResponse(BaseShiLiuResponse):
#     video_id: Optional[str] = None
#     status: Optional[str] = None
#     duration: Optional[float] = None
#     video_url: Optional[str] = None
#     gif_url: Optional[str] = None
#     thumbnail_url: Optional[str] = None
#     created_at: Optional[int] = None
#     error_details: Optional[Dict[str, Any]] = None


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
            api_call: 异步API调用函数
            response_model_class: 用于验证API响应的Pydantic模型类
            mcp_response_class: MCP响应的Pydantic模型类
            error_msg: 验证失败时返回的错误消息
            **kwargs: 响应转换的额外参数

        Returns:
            MCP响应对象
        """
        try:
            # 调用API
            result = await api_call()

            # 验证响应
            validated_response = response_model_class.model_validate(result)

            # 检查API返回的code状态
            if validated_response.code == 0:
                if validated_response.data:
                    # 成功且有数据
                    return self._transform_to_mcp_response(
                        validated_response.data, mcp_response_class, **kwargs
                    )
                else:
                    # 成功但无数据
                    return mcp_response_class(code=0, msg="Success but no data")
            else:
                # API返回错误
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
            # Use the provided transform function
            transform_func = kwargs.pop("transform_func")
            return transform_func(data, mcp_response_class)

        # Apply lambda functions to data if provided or use direct values
        processed_kwargs = {"code": 0, "msg": ""}  # 成功响应设置 code=0 和默认 msg
        for key, value in kwargs.items():
            if callable(value):
                processed_kwargs[key] = value(data)
            else:
                processed_kwargs[key] = value

        return mcp_response_class(**processed_kwargs)

    async def get_remaining_credits(self) -> MCPGetCreditsResponse:
        """Get the remaining credits from the API."""

        async def api_call():
            return await self._make_request("asset/get", method="POST")

        def transform_data(data, mcp_class):
            # data 是 QuotaDetails 对象，直接访问 validPoint 属性
            return mcp_class(code=0, msg="", remaining_credits=data.validPoint)

        return await self._handle_api_request(
            api_call=api_call,
            response_model_class=QuotaResponse,
            mcp_response_class=MCPGetCreditsResponse,
            error_msg="No quota information found.",
            transform_func=transform_data,
        )

    async def get_avatar_list(self) -> MCPAvatarListResponse:
        """Get the list of available avatars from the API."""

        async def api_call():
            return await self._make_request("avatar/list", method="POST")

        def transform_data(data, mcp_class):
            # data 是 List[Avatar] 对象，转换为字典列表
            avatar_dicts = [{"avatarId": avatar.avatarId, "title": avatar.title} for avatar in data]
            return mcp_class(code=0, msg="", avatars=avatar_dicts)

        return await self._handle_api_request(
            api_call=api_call,
            response_model_class=AvatarListResponse,
            mcp_response_class=MCPAvatarListResponse,
            error_msg="No avatars found.",
            transform_func=transform_data,
        )

    async def get_speaker_list(self) -> MCPSpeakerListResponse:
        """Get the list of available speakers from the API."""

        async def api_call():
            return await self._make_request("speaker/list", method="POST")

        def transform_data(data, mcp_class):
            # data 是 List[Speaker] 对象，转换为字典列表
            speaker_dicts = [{"title": speaker.title, "speakerId": speaker.speakerId} for speaker in data]
            return mcp_class(code=0, msg="", speakers=speaker_dicts)

        return await self._handle_api_request(
            api_call=api_call,
            response_model_class=SpeakerListResponse,
            mcp_response_class=MCPSpeakerListResponse,
            error_msg="No speakers found.",
            transform_func=transform_data,
        )

    async def get_video_generation_status(self, video_id: int) -> MCPVideoGenerationStatusResponse:
        """Get the status of a video generation from the API."""

        async def api_call():
            return await self._make_request("video/status", method="POST", data={"videoId": video_id})

        def transform_data(data, mcp_class):
            # data 是 VideoStatusData 对象，转换为MCP响应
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
            response_model_class=VideoStatusQueryResponse,
            mcp_response_class=MCPVideoGenerationStatusResponse,
            error_msg="No video status found.",
            transform_func=transform_data,
        )

    async def create_video(self, avatar_id: int, speaker_id: int, text: str, title: Optional[str] = None) -> MCPVideoCreateResponse:
        """Create a new video using the ShiLiu API."""

        async def api_call():
            request_data = {
                "avatarId": avatar_id,
                "speakerId": speaker_id,
                "text": text
            }
            if title is not None:
                request_data["title"] = title
            
            return await self._make_request("video/createByText", method="POST", data=request_data)

        def transform_data(data, mcp_class):
            # data 是 VideoCreateData 对象，转换为MCP响应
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

    async def get_avatar_generation_status(self, avatar_id: int) -> MCPAvatarGenerationStatusResponse:
        """Get the status of a video generation from the API."""

        async def api_call():
            return await self._make_request("avatar/status", method="POST", data={"avatarId": avatar_id})

        def transform_data(data, mcp_class):
            # data 是 AvatarStatusData 对象，转换为MCP响应
            return mcp_class(
                code=0, 
                msg="", 
                progress=data.progress,
                status=data.status,
                title=data.title,
            )

        return await self._handle_api_request(
            api_call=api_call,
            response_model_class=AvatarStatusQueryResponse,
            mcp_response_class=MCPAvatarGenerationStatusResponse,
            error_msg="No avatar status found.",
            transform_func=transform_data,
        )

    async def create_avatar_by_image(self, image_url: str, title: Optional[str] = None) -> MCPAvatarCreateResponse:
        """Create a new video using the ShiLiu API."""

        async def api_call():
            request_data = {
                "imageUrl": image_url
            }
            if title is not None:
                request_data["title"] = title
            
            return await self._make_request("avatar/createByImage", method="POST", data=request_data)

        def transform_data(data, mcp_class):
            # data 是 Avatar 对象，转换为MCP响应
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