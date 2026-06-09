import asyncio
import logging
import os
import tempfile
import aiohttp
from shazamio import Shazam

logger = logging.getLogger(__name__)

shazam = Shazam()


async def identify_song(audio_path: str) -> dict | None:
    """
    Audio faylni Shazam orqali aniqlaydi.
    """
    try:
        out = await shazam.recognize(audio_path)

        if not out.get("matches"):
            return None

        track = out.get("track", {})
        sections = track.get("sections", [])

        # Asosiy ma'lumotlar
        result = {
            "title": track.get("title", "Noma'lum"),
            "artist": track.get("subtitle", "Noma'lum"),
            "album": None,
            "year": None,
            "genre": None,
            "cover_url": None,
            "youtube_url": None,
            "spotify_url": None,
            "apple_url": None,
        }

        # Muqova rasmi
        images = track.get("images", {})
        result["cover_url"] = images.get("coverart") or images.get("background")

        # Metadata (album, yil, janr)
        metadata = track.get("sections", [])
        for section in metadata:
            if section.get("type") == "SONG":
                for meta in section.get("metadata", []):
                    title_lower = meta.get("title", "").lower()
                    if "album" in title_lower:
                        result["album"] = meta.get("text")
                    elif "released" in title_lower or "yil" in title_lower:
                        result["year"] = meta.get("text")
                    elif "label" in title_lower:
                        pass

        # Tashqi havolalar
        hub = track.get("hub", {})
        providers = hub.get("providers", [])
        for provider in providers:
            provider_name = provider.get("caption", "").lower()
            actions = provider.get("actions", [])
            for action in actions:
                uri = action.get("uri", "")
                if "spotify" in provider_name:
                    result["spotify_url"] = uri
                elif "apple" in provider_name or "itunes" in provider_name:
                    result["apple_url"] = uri

        # YouTube havola
        options = track.get("urlparams", {})
        if options.get("{tracktitle}") and options.get("{trackartist}"):
            title = options["{tracktitle}"]
            artist = options["{trackartist}"]
            query = f"{artist} {title}".replace(" ", "+")
            result["youtube_url"] = f"https://www.youtube.com/results?search_query={query}"

        return result

    except Exception as e:
        logger.error(f"Shazam identify error: {e}")
        return None


async def search_song(query: str) -> list:
    """
    Qo'shiq nomini Shazam orqali qidiradi.
    """
    try:
        results = await shazam.search_track(query=query, limit=5)
        tracks = results.get("tracks", {}).get("hits", [])

        songs = []
        for hit in tracks:
            track = hit.get("track", {})
            songs.append({
                "title": track.get("title", "Noma'lum"),
                "artist": track.get("subtitle", "Noma'lum"),
                "cover_url": track.get("images", {}).get("coverart"),
                "key": track.get("key"),
            })

        return songs

    except Exception as e:
        logger.error(f"Shazam search error: {e}")
        return []
