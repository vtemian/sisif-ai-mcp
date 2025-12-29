"""Tests for MCP server functionality"""

import pytest
from unittest.mock import AsyncMock
from mcp.types import TextContent
from sisif_mcp_server.server import (
    _handle_generate_video,
    _handle_check_video_status,
    _handle_get_video_details,
    _handle_list_videos,
    _handle_get_api_health,
)
from sisif_mcp_server.client import VideoGenerationResponse, VideoStatusResponse, VideoResponse, APIHealthResponse


@pytest.fixture
def mock_client():
    """Create mock API client"""
    return AsyncMock()


@pytest.mark.asyncio
async def test_handle_generate_video_success(mock_client):
    """Test successful video generation handling"""

    # Mock API response
    mock_client.generate_video.return_value = VideoGenerationResponse(
        id=123,
        status="PENDING",
        prompt="Test video",
        duration=10,
        resolution="medium",
        credits_used=2,
        created_at="2024-01-01T00:00:00Z",
    )

    arguments = {"prompt": "Test video", "duration": 10, "resolution": "medium"}

    result = await _handle_generate_video(mock_client, arguments)

    assert len(result) == 1
    assert isinstance(result[0], TextContent)
    assert "Video generation started successfully!" in result[0].text
    assert "**Video ID:** 123" in result[0].text
    assert "**Status:** PENDING" in result[0].text

    mock_client.generate_video.assert_called_once_with(prompt="Test video", duration=10, resolution="medium")


@pytest.mark.asyncio
async def test_handle_generate_video_missing_prompt(mock_client):
    """Test video generation with missing prompt"""

    arguments = {"duration": 10}

    result = await _handle_generate_video(mock_client, arguments)

    assert len(result) == 1
    assert "Error: 'prompt' parameter is required" in result[0].text
    mock_client.generate_video.assert_not_called()


@pytest.mark.asyncio
async def test_handle_generate_video_invalid_duration(mock_client):
    """Test video generation with invalid duration"""

    arguments = {
        "prompt": "Test video",
        "duration": 100,  # Invalid - too long
    }

    result = await _handle_generate_video(mock_client, arguments)

    assert len(result) == 1
    assert "Error: 'duration' must be an integer between 5 and 60" in result[0].text
    mock_client.generate_video.assert_not_called()


@pytest.mark.asyncio
async def test_handle_check_video_status_success(mock_client):
    """Test successful video status checking"""

    # Mock API response
    mock_client.get_video_status.return_value = VideoStatusResponse(
        id=123,
        status="READY",
        progress=100,
        video_url="https://example.com/video.mp4",
        created_at="2024-01-01T00:00:00Z",
        updated_at="2024-01-01T00:05:00Z",
    )

    arguments = {"video_id": 123}

    result = await _handle_check_video_status(mock_client, arguments)

    assert len(result) == 1
    assert "✅ **Video Status Report**" in result[0].text
    assert "**Video ID:** 123" in result[0].text
    assert "**Status:** READY" in result[0].text
    assert "**Progress:** 100%" in result[0].text
    assert "Video generation completed!" in result[0].text

    mock_client.get_video_status.assert_called_once_with(123)


@pytest.mark.asyncio
async def test_handle_check_video_status_missing_id(mock_client):
    """Test video status check with missing video ID"""

    arguments = {}

    result = await _handle_check_video_status(mock_client, arguments)

    assert len(result) == 1
    assert "Error: 'video_id' parameter is required" in result[0].text
    mock_client.get_video_status.assert_not_called()


@pytest.mark.asyncio
async def test_handle_list_videos_success(mock_client):
    """Test successful video listing"""

    # Mock API response
    mock_client.list_videos.return_value = [
        VideoResponse(
            id=123,
            prompt="Test video 1",
            status="READY",
            video_url="https://example.com/1.mp4",
            duration=10,
            resolution="medium",
            featured=False,
            created_at="2024-01-01T00:00:00Z",
            updated_at="2024-01-01T00:05:00Z",
        ),
        VideoResponse(
            id=124,
            prompt="Test video 2",
            status="PROCESSING",
            video_url=None,
            duration=5,
            resolution="low",
            featured=True,
            created_at="2024-01-01T01:00:00Z",
            updated_at="2024-01-01T01:03:00Z",
        ),
    ]

    arguments = {"limit": 10, "offset": 0}

    result = await _handle_list_videos(mock_client, arguments)

    assert len(result) == 1
    assert "📹 **Your Videos**" in result[0].text
    assert "showing 2 videos" in result[0].text
    assert "1. Video #123" in result[0].text
    assert "2. Video #124" in result[0].text
    assert "⭐" in result[0].text  # Featured video emoji

    mock_client.list_videos.assert_called_once_with(limit=10, offset=0)


@pytest.mark.asyncio
async def test_handle_list_videos_empty(mock_client):
    """Test video listing with no videos"""

    mock_client.list_videos.return_value = []

    arguments = {"limit": 10, "offset": 0}

    result = await _handle_list_videos(mock_client, arguments)

    assert len(result) == 1
    assert "📂 No videos found." in result[0].text

    mock_client.list_videos.assert_called_once_with(limit=10, offset=0)


@pytest.mark.asyncio
async def test_handle_get_api_health_success(mock_client):
    """Test successful API health check"""

    # Mock API response
    mock_client.get_api_health.return_value = APIHealthResponse(
        status="healthy",
        timestamp="2024-01-01T00:00:00Z",
        version="1.0.0",
        uptime="5 days",
        requests_processed=12345,
        active_generations=3,
    )

    arguments = {}

    result = await _handle_get_api_health(mock_client, arguments)

    assert len(result) == 1
    assert "✅ **Sisif AI API Health Status**" in result[0].text
    assert "**Status:** healthy" in result[0].text
    assert "**Version:** 1.0.0" in result[0].text
    assert "**Requests Processed:** 12,345" in result[0].text
    assert "All systems operational!" in result[0].text

    mock_client.get_api_health.assert_called_once()


@pytest.mark.asyncio
async def test_handle_get_video_details_success(mock_client):
    """Test successful video details retrieval"""

    # Mock API response
    mock_client.get_video_details.return_value = VideoResponse(
        id=123,
        prompt="A beautiful sunset over the ocean",
        status="READY",
        video_url="https://example.com/video.mp4",
        duration=15,
        resolution="high",
        featured=True,
        created_at="2024-01-01T00:00:00Z",
        updated_at="2024-01-01T00:05:00Z",
    )

    arguments = {"video_id": 123}

    result = await _handle_get_video_details(mock_client, arguments)

    assert len(result) == 1
    assert "📹 **Video Details**" in result[0].text
    assert "**ID:** 123" in result[0].text
    assert "**Prompt:** A beautiful sunset over the ocean" in result[0].text
    assert "**Status:** READY" in result[0].text
    assert "**Duration:** 15 seconds" in result[0].text
    assert "**Resolution:** high" in result[0].text
    assert "**Featured:** ⭐ Yes" in result[0].text
    assert "**Video URL:** https://example.com/video.mp4" in result[0].text

    mock_client.get_video_details.assert_called_once_with(123)
