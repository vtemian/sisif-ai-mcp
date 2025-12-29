# Sisif MCP Server Usage Guide

This guide shows you how to use the Sisif AI Video Generation MCP Server with different MCP clients.

## Quick Start

1. **Install the server**:
```bash
cd mcp-server
pip install -e .
```

2. **Set your API key**:
```bash
export SISIF_API_KEY="sk_live_your_api_key_here"
```

3. **Add to your MCP client configuration**.

## Usage with Claude Desktop

Add this to your Claude Desktop MCP configuration file:

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`  
**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "sisif": {
      "command": "sisif-mcp-server",
      "env": {
        "SISIF_API_KEY": "sk_live_your_api_key_here"
      }
    }
  }
}
```

## Usage Examples

### Generate a Video

```
Please generate a video of "A cat playing with a ball of yarn in a sunny garden" that's 10 seconds long in medium resolution.
```

Claude will use the `generate_video` tool and return:
- Video ID for tracking
- Generation status
- Credits used
- Estimated completion time

### Check Video Status

```
Check the status of video ID 123
```

Claude will use the `check_video_status` tool and return:
- Current status (PENDING, PROCESSING, READY, ERROR)
- Progress percentage
- Video URL (when ready)
- Error details (if failed)

### List Your Videos

```
Show me my recent videos
```

Claude will use the `list_videos` tool and display:
- Video IDs and prompts
- Status indicators with emojis
- Creation dates
- Download links (when available)

### Get Video Details

```
Get details for video 123
```

Claude will use the `get_video_details` tool and show:
- Complete video information
- Metadata (resolution, duration, etc.)
- Featured status
- Timestamps

### Check API Health

```
Is the Sisif API working properly?
```

Claude will use the `get_api_health` tool and report:
- API status and uptime
- Performance metrics
- System health indicators

## Tool Parameters

### generate_video
- **prompt** (required): Text description of the video content (max 1000 chars)
- **duration** (optional): Video length in seconds (5-60, default: 5)
- **resolution** (optional): "low", "medium", or "high" (default: "low")

### check_video_status
- **video_id** (required): Integer ID of the video to check

### get_video_details
- **video_id** (required): Integer ID of the video

### list_videos
- **limit** (optional): Max videos to return (1-100, default: 10)
- **offset** (optional): Skip N videos for pagination (default: 0)

### get_api_health
- No parameters required

## Status Indicators

The server uses emojis to make status clear:

- ⏳ **PENDING** - Video is queued for generation
- ⚙️ **PROCESSING** - Video is being generated
- ✅ **READY** - Video generation completed successfully
- ❌ **ERROR** - Video generation failed
- ⭐ **Featured** - Video is marked as featured
- 🟢 **Healthy** - API is operational
- 🔴 **Unhealthy** - API has issues

## Common Workflows

### Basic Video Creation
1. Generate video with `generate_video`
2. Note the returned video ID
3. Check progress with `check_video_status`
4. Download when status is READY

### Batch Processing
1. Generate multiple videos
2. Use `list_videos` to see all your videos
3. Check status of specific videos as needed
4. Download completed videos

### Error Handling
- If generation fails, check `error_message` in status
- Verify your API key and credits
- Check API health if having connection issues
- Contact support with video ID for assistance

## Troubleshooting

### "API key not found" Error
- Verify `SISIF_API_KEY` environment variable is set
- Ensure API key starts with `sk_live_`
- Check that key hasn't been revoked

### "Insufficient credits" Error
- Check your account balance at https://sisif.ai/users/profile/
- Upgrade your subscription if needed
- Each video costs credits based on duration and resolution

### Connection Errors
- Check your internet connection
- Verify `SISIF_API_URL` if using custom endpoint
- Check API health status

### Video Generation Stuck
- Check status after reasonable time (5-20 minutes)
- Video may be in queue during high demand
- Contact support if stuck for >30 minutes

## Integration Tips

### Custom Prompts
- Be specific and descriptive
- Include style, mood, and visual elements
- Mention camera movements or transitions
- Keep under 1000 characters

### Optimization
- Start with "low" resolution for testing
- Use shorter durations to save credits
- Generate multiple variations of successful prompts

### Automation
- Use `list_videos` to track batch jobs
- Implement retry logic for failed generations
- Monitor API health before large batches

## Support

- **Documentation**: https://sisif.ai/api/
- **Email**: hello@sisif.ai
- **Account Management**: https://sisif.ai/users/api-keys/