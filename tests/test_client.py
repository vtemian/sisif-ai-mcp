"""Tests for Sisif API client"""

import pytest
import httpx
from unittest.mock import AsyncMock, patch
from sisif_mcp_server.client import SisifAPIClient, SisifAPIError


@pytest.fixture
def api_client():
    """Create test API client"""
    return SisifAPIClient(api_key="test-key", base_url="https://test.api.com", timeout=10, max_retries=1)


@pytest.mark.asyncio
async def test_generate_video_success(api_client):
    """Test successful video generation"""

    mock_response = {
        "id": 123,
        "status": "PENDING",
        "prompt": "Test prompt",
        "duration": 10,
        "resolution": "medium",
        "credits_used": 2,
        "created_at": "2024-01-01T00:00:00Z",
    }

    with patch.object(api_client, "_request", new_callable=AsyncMock) as mock_request:
        mock_request.return_value = mock_response

        result = await api_client.generate_video(prompt="Test prompt", duration=10, resolution="medium")

        assert result.id == 123
        assert result.status == "PENDING"
        assert result.prompt == "Test prompt"
        assert result.duration == 10
        assert result.resolution == "medium"
        assert result.credits_used == 2

        mock_request.assert_called_once_with(
            "POST", "/videos/generate/", json_data={"prompt": "Test prompt", "duration": 10, "resolution": "medium"}
        )


@pytest.mark.asyncio
async def test_get_video_status_success(api_client):
    """Test successful video status check"""

    mock_response = {
        "id": 123,
        "status": "READY",
        "progress": 100,
        "video_url": "https://example.com/video.mp4",
        "created_at": "2024-01-01T00:00:00Z",
        "updated_at": "2024-01-01T00:05:00Z",
    }

    with patch.object(api_client, "_request", new_callable=AsyncMock) as mock_request:
        mock_request.return_value = mock_response

        result = await api_client.get_video_status(123)

        assert result.id == 123
        assert result.status == "READY"
        assert result.progress == 100
        assert result.video_url == "https://example.com/video.mp4"

        mock_request.assert_called_once_with("GET", "/videos/123/status/")


@pytest.mark.asyncio
async def test_list_videos_success(api_client):
    """Test successful video listing"""

    mock_response = {
        "results": [
            {
                "id": 123,
                "prompt": "Test 1",
                "status": "READY",
                "video_url": "https://example.com/1.mp4",
                "duration": 5,
                "resolution": "low",
                "featured": False,
                "created_at": "2024-01-01T00:00:00Z",
                "updated_at": "2024-01-01T00:05:00Z",
            }
        ]
    }

    with patch.object(api_client, "_request", new_callable=AsyncMock) as mock_request:
        mock_request.return_value = mock_response

        result = await api_client.list_videos(limit=10, offset=0)

        assert len(result) == 1
        assert result[0].id == 123
        assert result[0].prompt == "Test 1"

        mock_request.assert_called_once_with("GET", "/videos/", params={"limit": 10, "offset": 0})


@pytest.mark.asyncio
async def test_api_error_handling(api_client):
    """Test API error handling"""

    mock_response = httpx.Response(status_code=400, json={"error": "invalid_request", "message": "Invalid prompt"})

    with patch.object(api_client.client, "request", new_callable=AsyncMock) as mock_request:
        mock_request.return_value = mock_response

        with pytest.raises(SisifAPIError) as exc_info:
            await api_client.generate_video("invalid")

        assert exc_info.value.status_code == 400
        assert "Invalid prompt" in str(exc_info.value)


@pytest.mark.asyncio
async def test_client_from_env():
    """Test creating client from environment variables"""

    with patch.dict(
        "os.environ",
        {
            "SISIF_API_KEY": "test-key",
            "SISIF_API_URL": "https://test.com/api",
            "SISIF_TIMEOUT": "60",
            "SISIF_MAX_RETRIES": "5",
        },
    ):
        client = SisifAPIClient.from_env()

        assert client.api_key == "test-key"
        assert client.base_url == "https://test.com/api"
        assert client.timeout == 60
        assert client.max_retries == 5


def test_client_from_env_missing_key():
    """Test error when API key is missing"""

    with patch.dict("os.environ", {}, clear=True):
        with pytest.raises(ValueError, match="SISIF_API_KEY environment variable is required"):
            SisifAPIClient.from_env()
