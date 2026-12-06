"""
Fetch tweet text + media from a public X/Twitter URL
using the free FxTwitter API (no auth needed).
"""
import re
import requests

FXTWITTER_API = "https://api.fxtwitter.com/status/{tid}"
TIMEOUT = 10


def extract_tweet_id(url: str):
    """Extract numeric tweet ID from x.com / twitter.com URL."""
    if not url:
        return None
    match = re.search(r"/status(?:es)?/(\d+)", url)
    return match.group(1) if match else None


def fetch_tweet(url: str) -> dict:
    """
    Returns:
        {
          "url":        original url,
          "tweet_id":   str,
          "text":       tweet body (caption),
          "author":     @handle,
          "created_at": ISO date,
          "image_url":  direct image URL or None,
          "error":      present only on failure
        }
    """
    url = (url or "").strip()
    tweet_id = extract_tweet_id(url)

    if not tweet_id:
        return {"url": url, "error": "Invalid tweet URL"}

    try:
        r = requests.get(FXTWITTER_API.format(tid=tweet_id), timeout=TIMEOUT)
        r.raise_for_status()
        data = r.json()
    except Exception as e:
        return {"url": url, "tweet_id": tweet_id, "error": f"Fetch failed: {e}"}

    tweet = data.get("tweet") or {}
    author = tweet.get("author") or {}
    media = tweet.get("media") or {}
    photos = media.get("photos") or []

    return {
        "url": url,
        "tweet_id": tweet_id,
        "text": tweet.get("text", "") or "",
        "author": author.get("screen_name", ""),
        "created_at": tweet.get("created_at", ""),
        "image_url": photos[0].get("url") if photos else None,
    }


def fetch_many(urls: list) -> list:
    """Fetch multiple tweet URLs (one per line input)."""
    results = []
    for u in urls:
        u = u.strip()
        if u:
            results.append(fetch_tweet(u))
    return results