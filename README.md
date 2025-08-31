# Random Pinboard - Alfred Workflow

> 🤖 *This workflow was developed with [Claude Code](https://claude.ai/code)*

Randomly select and open bookmarks from your Pinboard account.

## Installation

Click **[Random-Pinboard.alfredworkflow](Random-Pinboard.alfredworkflow)** → Click "View raw" to install.

## Setup

1. Get your Pinboard API token:
   - Visit: https://pinboard.in/settings/password
   - Copy your API token (format: `username:NNNNNN`)
2. Configure in Alfred: Right-click workflow → "Configure Workflow Environment Variables"
   - Add your Pinboard API token

## Usage

- `pinboard` - Random bookmark from your entire collection  
- `pinboard work` - Random bookmark tagged with "work"
- `pinboard python` - Random bookmark tagged with "python"

## Features

- Smart caching (5 minutes) respects Pinboard API rate limits
- Tag-based filtering for focused discovery
- Fetches all your bookmarks for maximum variety
- Error logging and graceful failure handling

## Notes

- Caches bookmarks for 5 minutes (Pinboard allows `posts/all` once every 5 minutes)
- Uses Pinboard API v1 with token authentication
- Check `~/.alfred_random_pinboard.log` for errors
- API token can be regenerated on your Pinboard settings page