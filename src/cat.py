import os
import random
from typing import List, Optional

import aiohttp

CAT_API_URL = "https://api.thecatapi.com/v1"
CAT_API_KEY = os.getenv("CAT_API_KEY", "")


class CatAPIError(Exception):
    pass


def _headers():
    headers = {"User-Agent": "DiscordCatBot/1.0"}
    if CAT_API_KEY:
        headers["x-api-key"] = CAT_API_KEY
    return headers


async def fetch_cat_images(query: str, amount: int = 1) -> List[str]:
    """Fetch cat image URLs.

    - If query is provided, try to match it against breed names and fetch images for that breed.
    - Falls back to random cats when no breed matches.
    """
    amount = max(1, min(amount, 10))
    params = {"limit": amount}

    breed_id = None
    if query:
        breed_id = await _resolve_breed_id(query)
    if breed_id:
        params["breed_ids"] = breed_id

    async with aiohttp.ClientSession(headers=_headers()) as session:
        try:
            async with session.get(f"{CAT_API_URL}/images/search", params=params, timeout=10) as resp:
                if resp.status != 200:
                    return []
                data = await resp.json(content_type=None)
                urls = [item.get("url") for item in data if item.get("url")]
                random.shuffle(urls)
                return urls[:amount]
        except Exception:
            return []


async def search_breeds(prefix: str) -> List[str]:
    """Return breed suggestions matching the given prefix (case-insensitive)."""
    prefix = (prefix or "").strip()
    async with aiohttp.ClientSession(headers=_headers()) as session:
        try:
            async with session.get(f"{CAT_API_URL}/breeds/search", params={"q": prefix}, timeout=10) as resp:
                if resp.status != 200:
                    return []
                data = await resp.json(content_type=None)
                names = []
                seen = set()
                for item in data:
                    name = item.get("name")
                    if not name:
                        continue
                    lower = name.lower()
                    if lower in seen:
                        continue
                    seen.add(lower)
                    names.append(f"**{name}**")
                if not names:
                    return []
                names.sort()
                return names
        except Exception:
            return []


async def _resolve_breed_id(name: str) -> Optional[str]:
    """Resolve a user-friendly breed name to TheCatAPI breed ID."""
    prefix = (name or "").strip()
    if not prefix:
        return None

    async with aiohttp.ClientSession(headers=_headers()) as session:
        try:
            async with session.get(f"{CAT_API_URL}/breeds/search", params={"q": prefix}, timeout=10) as resp:
                if resp.status != 200:
                    return None
                data = await resp.json(content_type=None)
                if not data:
                    return None
                # Prefer exact match, otherwise take the first result
                prefix_lower = prefix.lower()
                exact = next((b for b in data if b.get("name", "").lower() == prefix_lower), None)
                chosen = exact or data[0]
                return chosen.get("id")
        except Exception:
            return None
