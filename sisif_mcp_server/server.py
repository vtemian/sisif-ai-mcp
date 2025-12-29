"""Sisif AI Video Generation MCP Server"""

import asyncio
import json
from mcp.server.models import InitializationOptions
from mcp.server import NotificationOptions, Server
from mcp.types import (
    Tool,
    TextContent,
)
from .client import SisifAPIClient, SisifAPIError


# Create MCP server instance
server = Server("sisif-video-generator")


@server.list_tools()
async def handle_list_tools() -> list[Tool]:
    """List available video generation tools"""

    return [
        Tool(
            name="generate_video",
            description="Generate an AI video from a text prompt",
            inputSchema={
                "type": "object",
                "properties": {
                    "prompt": {
                        "type": "string",
                        "description": "Text description of the video content to generate",
                        "maxLength": 1000,
                    },
                    "duration": {
                        "type": "integer",
                        "description": "Video duration in seconds (5-60)",
                        "minimum": 5,
                        "maximum": 60,
                        "default": 5,
                    },
                    "resolution": {
                        "type": "string",
                        "description": "Video resolution",
                        "enum": ["low", "medium", "high"],
                        "default": "low",
                    },
                },
                "required": ["prompt"],
            },
        ),
        Tool(
            name="check_video_status",
            description="Check the generation status and progress of a video",
            inputSchema={
                "type": "object",
                "properties": {"video_id": {"type": "integer", "description": "The ID of the video to check"}},
                "required": ["video_id"],
            },
        ),
        Tool(
            name="get_video_details",
            description="Get detailed information about a specific video",
            inputSchema={
                "type": "object",
                "properties": {"video_id": {"type": "integer", "description": "The ID of the video"}},
                "required": ["video_id"],
            },
        ),
        Tool(
            name="list_videos",
            description="List all videos for the authenticated user",
            inputSchema={
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of videos to return",
                        "minimum": 1,
                        "maximum": 100,
                        "default": 10,
                    },
                    "offset": {
                        "type": "integer",
                        "description": "Number of videos to skip for pagination",
                        "minimum": 0,
                        "default": 0,
                    },
                },
                "required": [],
            },
        ),
        Tool(
            name="get_api_health",
            description="Check the health status of the Sisif AI API",
            inputSchema={"type": "object", "properties": {}, "required": []},
        ),
    ]


@server.call_tool()
async def handle_call_tool(name: str, arguments: dict | None) -> list[TextContent]:
    """Handle tool execution requests"""

    if arguments is None:
        arguments = {}

    try:
        # Create API client from environment
        async with SisifAPIClient.from_env() as client:
            if name == "generate_video":
                return await _handle_generate_video(client, arguments)

            elif name == "check_video_status":
                return await _handle_check_video_status(client, arguments)

            elif name == "get_video_details":
                return await _handle_get_video_details(client, arguments)

            elif name == "list_videos":
                return await _handle_list_videos(client, arguments)

            elif name == "get_api_health":
                return await _handle_get_api_health(client, arguments)

            else:
                return [TextContent(type="text", text=f"Unknown tool: {name}")]

    except SisifAPIError as e:
        error_msg = f"Sisif API Error: {e.message}"
        if e.status_code:
            error_msg += f" (HTTP {e.status_code})"
        if e.details:
            error_msg += f"\nDetails: {json.dumps(e.details, indent=2)}"
        return [TextContent(type="text", text=error_msg)]

    except Exception as e:
        return [TextContent(type="text", text=f"Unexpected error: {str(e)}")]


async def _handle_generate_video(client: SisifAPIClient, arguments: dict) -> list[TextContent]:
    """Handle video generation requests"""

    prompt = arguments.get("prompt")
    if not prompt:
        return [TextContent(type="text", text="Error: 'prompt' parameter is required")]

    duration = arguments.get("duration", 5)
    resolution = arguments.get("resolution", "low")

    # Validate parameters
    if not isinstance(duration, int) or duration < 5 or duration > 60:
        return [TextContent(type="text", text="Error: 'duration' must be an integer between 5 and 60")]

    if resolution not in ["low", "medium", "high"]:
        return [TextContent(type="text", text="Error: 'resolution' must be 'low', 'medium', or 'high'")]

    # Generate video
    response = await client.generate_video(prompt=prompt, duration=duration, resolution=resolution)

    # Format response
    result = f"""✅ Video generation started successfully!

**Video ID:** {response.id}
**Status:** {response.status}
**Prompt:** {response.prompt}
**Duration:** {response.duration} seconds
**Resolution:** {response.resolution}
**Credits Used:** {response.credits_used}
**Created:** {response.created_at}"""

    if response.estimated_completion:
        result += f"\n**Estimated Completion:** {response.estimated_completion}"

    result += f"\n\n💡 Use `check_video_status` with video ID {response.id} to monitor progress."

    return [TextContent(type="text", text=result)]


async def _handle_check_video_status(client: SisifAPIClient, arguments: dict) -> list[TextContent]:
    """Handle video status check requests"""

    video_id = arguments.get("video_id")
    if not video_id:
        return [TextContent(type="text", text="Error: 'video_id' parameter is required")]

    if not isinstance(video_id, int):
        return [TextContent(type="text", text="Error: 'video_id' must be an integer")]

    # Get video status
    status = await client.get_video_status(video_id)

    # Format response with status emoji
    status_emoji = {"PENDING": "⏳", "PROCESSING": "⚙️", "READY": "✅", "ERROR": "❌"}.get(status.status.upper(), "❓")

    result = f"""{status_emoji} **Video Status Report**

**Video ID:** {status.id}
**Status:** {status.status}
**Progress:** {status.progress}%
**Created:** {status.created_at}
**Updated:** {status.updated_at}"""

    if status.video_url:
        result += f"\n**Video URL:** {status.video_url}"

    if status.error_message:
        result += f"\n**Error:** {status.error_message}"

    # Add helpful status messages
    if status.status.upper() == "PROCESSING":
        result += f"\n\n🔄 Video is currently being generated... ({status.progress}% complete)"
    elif status.status.upper() == "READY":
        result += "\n\n🎉 Video generation completed! You can now download or view your video."
    elif status.status.upper() == "PENDING":
        result += "\n\n⏱️ Video is queued for generation. Please check back in a few moments."
    elif status.status.upper() == "ERROR":
        result += "\n\n💔 Video generation failed. Please try again or contact support."

    return [TextContent(type="text", text=result)]


async def _handle_get_video_details(client: SisifAPIClient, arguments: dict) -> list[TextContent]:
    """Handle video details requests"""

    video_id = arguments.get("video_id")
    if not video_id:
        return [TextContent(type="text", text="Error: 'video_id' parameter is required")]

    if not isinstance(video_id, int):
        return [TextContent(type="text", text="Error: 'video_id' must be an integer")]

    # Get video details
    video = await client.get_video_details(video_id)

    # Format response
    result = f"""📹 **Video Details**

**ID:** {video.id}
**Prompt:** {video.prompt}
**Status:** {video.status}
**Duration:** {video.duration} seconds
**Resolution:** {video.resolution}
**Created:** {video.created_at}
**Updated:** {video.updated_at}"""

    if video.video_url:
        result += f"\n**Video URL:** {video.video_url}"

    if video.featured:
        result += "\n**Featured:** ⭐ Yes"

    return [TextContent(type="text", text=result)]


async def _handle_list_videos(client: SisifAPIClient, arguments: dict) -> list[TextContent]:
    """Handle list videos requests"""

    limit = arguments.get("limit", 10)
    offset = arguments.get("offset", 0)

    # Validate parameters
    if not isinstance(limit, int) or limit < 1 or limit > 100:
        return [TextContent(type="text", text="Error: 'limit' must be an integer between 1 and 100")]

    if not isinstance(offset, int) or offset < 0:
        return [TextContent(type="text", text="Error: 'offset' must be a non-negative integer")]

    # Get videos list
    videos = await client.list_videos(limit=limit, offset=offset)

    if not videos:
        result = "📂 No videos found."
        if offset > 0:
            result += f" (showing results from offset {offset})"
        return [TextContent(type="text", text=result)]

    # Format response
    result = f"📹 **Your Videos** (showing {len(videos)} videos"
    if offset > 0:
        result += f", offset {offset}"
    result += ")\n\n"

    for i, video in enumerate(videos, 1):
        status_emoji = {"PENDING": "⏳", "PROCESSING": "⚙️", "READY": "✅", "ERROR": "❌"}.get(
            video.status.upper(), "❓"
        )

        featured_emoji = "⭐" if video.featured else ""

        result += f"**{i}. Video #{video.id}** {status_emoji} {featured_emoji}\n"
        result += f"   📝 {video.prompt[:60]}{'...' if len(video.prompt) > 60 else ''}\n"
        result += f"   ⏱️ {video.duration}s • {video.resolution} • {video.created_at[:10]}\n"
        if video.video_url:
            result += f"   🔗 {video.video_url}\n"
        result += "\n"

    result += "💡 Use `get_video_details` with a video ID for more information."

    return [TextContent(type="text", text=result)]


async def _handle_get_api_health(client: SisifAPIClient, arguments: dict) -> list[TextContent]:
    """Handle API health check requests"""

    # Get API health
    health = await client.get_api_health()

    # Format response with status emoji
    status_emoji = "✅" if health.status.lower() == "healthy" else "❌"

    result = f"""{status_emoji} **Sisif AI API Health Status**

**Status:** {health.status}
**Version:** {health.version}
**Uptime:** {health.uptime}
**Timestamp:** {health.timestamp}
**Requests Processed:** {health.requests_processed:,}
**Active Generations:** {health.active_generations}"""

    if health.status.lower() == "healthy":
        result += "\n\n🟢 All systems operational!"
    else:
        result += "\n\n🔴 Service may be experiencing issues."

    return [TextContent(type="text", text=result)]


async def main():
    """Main entry point for the MCP server"""

    # Import mcp.server.stdio for running the server
    from mcp.server.stdio import stdio_server

    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="sisif-video-generator",
                server_version="0.1.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )


if __name__ == "__main__":
    asyncio.run(main())
