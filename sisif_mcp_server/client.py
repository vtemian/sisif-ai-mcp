"""HTTP client for Sisif AI Video API"""

import asyncio
import os
from typing import Dict, Any, Optional, List
import httpx
from pydantic import BaseModel


class SisifAPIError(Exception):
    """Exception raised for Sisif API errors"""

    def __init__(self, message: str, status_code: Optional[int] = None, details: Optional[Dict] = None):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class VideoGenerationRequest(BaseModel):
    """Video generation request model"""

    prompt: str
    duration: int = 5
    resolution: str = "low"


class VideoResponse(BaseModel):
    """Video response model"""

    id: int
    prompt: str
    status: str
    video_url: Optional[str] = None
    duration: int
    resolution: str
    featured: bool = False
    created_at: str
    updated_at: str


class VideoGenerationResponse(BaseModel):
    """Video generation response model"""

    id: int
    status: str
    prompt: str
    duration: int
    resolution: str
    estimated_completion: Optional[str] = None
    credits_used: int
    created_at: str


class VideoStatusResponse(BaseModel):
    """Video status response model"""

    id: int
    status: str
    progress: int
    video_url: Optional[str] = None
    error_message: Optional[str] = None
    created_at: str
    updated_at: str


class APIHealthResponse(BaseModel):
    """API health response model"""

    status: str
    timestamp: str
    version: str
    uptime: str
    requests_processed: int
    active_generations: int


class SisifAPIClient:
    """HTTP client for Sisif AI Video API"""

    def __init__(self, api_key: str, base_url: str = "https://sisif.ai/api", timeout: int = 30, max_retries: int = 3):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries

        # Create HTTP client with retry configuration
        self.client = httpx.AsyncClient(
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "User-Agent": "sisif-mcp-server/0.1.0",
            },
            timeout=httpx.Timeout(timeout),
            limits=httpx.Limits(max_connections=10, max_keepalive_connections=5),
        )

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.aclose()

    async def _request(
        self, method: str, endpoint: str, json_data: Optional[Dict] = None, params: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """Make HTTP request with retry logic"""

        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        for attempt in range(self.max_retries + 1):
            try:
                response = await self.client.request(method=method, url=url, json=json_data, params=params)

                # Check for HTTP errors
                if response.status_code >= 400:
                    error_data = {}
                    try:
                        error_data = response.json()
                    except Exception:
                        pass

                    message = error_data.get("message", f"HTTP {response.status_code}")
                    raise SisifAPIError(message=message, status_code=response.status_code, details=error_data)

                return response.json()

            except httpx.TimeoutException:
                if attempt == self.max_retries:
                    raise SisifAPIError("Request timeout after retries")
                await asyncio.sleep(2**attempt)  # Exponential backoff

            except httpx.ConnectError:
                if attempt == self.max_retries:
                    raise SisifAPIError("Failed to connect to Sisif API")
                await asyncio.sleep(2**attempt)

            except SisifAPIError:
                # Don't retry API errors (4xx, 5xx)
                raise

            except Exception as e:
                if attempt == self.max_retries:
                    raise SisifAPIError(f"Unexpected error: {str(e)}")
                await asyncio.sleep(2**attempt)

    async def generate_video(self, prompt: str, duration: int = 5, resolution: str = "low") -> VideoGenerationResponse:
        """Generate a new video"""

        request_data = {"prompt": prompt, "duration": duration, "resolution": resolution}

        response_data = await self._request("POST", "/videos/generate/", json_data=request_data)
        return VideoGenerationResponse(**response_data)

    async def get_video_status(self, video_id: int) -> VideoStatusResponse:
        """Get video generation status"""

        response_data = await self._request("GET", f"/videos/{video_id}/status/")
        return VideoStatusResponse(**response_data)

    async def get_video_details(self, video_id: int) -> VideoResponse:
        """Get detailed video information"""

        response_data = await self._request("GET", f"/videos/{video_id}/")
        return VideoResponse(**response_data)

    async def list_videos(self, limit: int = 10, offset: int = 0) -> List[VideoResponse]:
        """List user's videos"""

        params = {"limit": limit, "offset": offset}
        response_data = await self._request("GET", "/videos/", params=params)

        # Handle paginated response
        if isinstance(response_data, dict) and "results" in response_data:
            videos_data = response_data["results"]
        else:
            videos_data = response_data

        return [VideoResponse(**video) for video in videos_data]

    async def get_api_health(self) -> APIHealthResponse:
        """Check API health"""

        response_data = await self._request("GET", "/health/")
        return APIHealthResponse(**response_data)

    @classmethod
    def from_env(cls) -> "SisifAPIClient":
        """Create client from environment variables"""

        api_key = os.getenv("SISIF_API_KEY")
        if not api_key:
            raise ValueError("SISIF_API_KEY environment variable is required")

        base_url = os.getenv("SISIF_API_URL", "https://sisif.ai/api")
        timeout = int(os.getenv("SISIF_TIMEOUT", "30"))
        max_retries = int(os.getenv("SISIF_MAX_RETRIES", "3"))

        return cls(api_key=api_key, base_url=base_url, timeout=timeout, max_retries=max_retries)
