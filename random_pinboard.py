#!/usr/bin/env python3

import json
import os
import random
import sys
import urllib.request
import urllib.parse
from datetime import datetime, timedelta


def load_dotenv():
    """Load environment variables from .env file"""
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    if line.startswith("export "):
                        line = line[7:]
                    key, value = line.split("=", 1)
                    os.environ[key.strip()] = value.strip().strip("\"'")


load_dotenv()

CACHE_FILE = os.path.expanduser("~/.alfred_random_pinboard_cache.json")
CACHE_DURATION = 300  # 5 minutes (Pinboard API allows posts/all once every 5 minutes)


class PinboardManager:
    def __init__(self):
        self.pinboard_token = os.getenv("PINBOARD_TOKEN")

    def get_pinboard_bookmarks(self):
        """Fetch all bookmarks from Pinboard"""
        if not self.pinboard_token:
            return []

        try:
            url = "https://api.pinboard.in/v1/posts/all"
            params = {"auth_token": self.pinboard_token, "format": "json"}

            request_url = f"{url}?{urllib.parse.urlencode(params)}"
            req = urllib.request.Request(request_url)

            with urllib.request.urlopen(req, timeout=15) as response:
                data = json.loads(response.read().decode())

            bookmarks = []
            for item in data:
                title = item.get("description", "Untitled")
                url = item.get("href", "")
                tags = item.get("tags", "")

                if url and title:
                    bookmarks.append(
                        {"title": title, "url": url, "source": "Pinboard", "tags": tags}
                    )

            return bookmarks

        except Exception as e:
            self.log_error(f"Pinboard API error: {str(e)}")
            return []

    def load_cache(self):
        """Load cached bookmarks if still valid"""
        try:
            if os.path.exists(CACHE_FILE):
                with open(CACHE_FILE, "r") as f:
                    cache_data = json.load(f)

                cache_time = datetime.fromisoformat(cache_data.get("timestamp", ""))
                if datetime.now() - cache_time < timedelta(seconds=CACHE_DURATION):
                    return cache_data.get("bookmarks", [])
        except Exception:
            pass
        return None

    def save_cache(self, bookmarks):
        """Save bookmarks to cache"""
        try:
            cache_data = {
                "timestamp": datetime.now().isoformat(),
                "bookmarks": bookmarks,
            }
            with open(CACHE_FILE, "w") as f:
                json.dump(cache_data, f)
        except Exception as e:
            self.log_error(f"Cache save error: {str(e)}")

    def get_all_bookmarks(self, force_refresh=False):
        """Get all bookmarks from Pinboard"""
        if not force_refresh:
            cached_bookmarks = self.load_cache()
            if cached_bookmarks:
                return cached_bookmarks

        bookmarks = self.get_pinboard_bookmarks()

        if bookmarks:
            self.save_cache(bookmarks)

        return bookmarks

    def filter_bookmarks(self, bookmarks, tag_filter=None):
        """Filter bookmarks by tag"""
        if not tag_filter:
            return bookmarks

        tag_filter = tag_filter.lower()
        filtered = []
        for bookmark in bookmarks:
            tags = bookmark.get("tags", "").lower()
            if tag_filter in tags.split():
                filtered.append(bookmark)

        return filtered if filtered else bookmarks

    def log_error(self, message):
        """Log error messages"""
        try:
            log_file = os.path.expanduser("~/.alfred_random_pinboard.log")
            with open(log_file, "a") as f:
                f.write(f"{datetime.now().isoformat()}: {message}\n")
        except Exception:
            pass


def main():
    """Select and output one random Pinboard bookmark URL"""
    query = sys.argv[1] if len(sys.argv) > 1 else ""

    pinboard_manager = PinboardManager()

    # Parse for tag filtering
    parts = query.strip().split()
    tag_filter = parts[0] if parts else None

    # Get bookmarks and filter
    bookmarks = pinboard_manager.get_all_bookmarks()
    bookmarks = pinboard_manager.filter_bookmarks(bookmarks, tag_filter)

    # Pick one random bookmark and output the URL
    if bookmarks:
        random_bookmark = random.choice(bookmarks)
        print(random_bookmark["url"])
    else:
        print("No bookmarks found")


if __name__ == "__main__":
    main()
