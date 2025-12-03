import asyncio
from typing import Any

import aiohttp


async def _fetch_page(session: aiohttp.ClientSession, url: str, skip: int, limit: int) -> list[dict[str, Any]]:
    params = {"limit": limit, "skip": skip}
    async with session.get(url, params=params, timeout=20) as resp:
        resp.raise_for_status()
        data = await resp.json()
        return data.get("products", []) or data.get("posts", []) or data


async def fetch_products(base_url: str, total_pages: int, page_size: int) -> list[dict[str, Any]]:
    tasks = []
    async with aiohttp.ClientSession() as session:
        for page in range(total_pages):
            skip = page * page_size
            tasks.append(_fetch_page(session, base_url, skip, page_size))
        pages = await asyncio.gather(*tasks)
    combined: list[dict[str, Any]] = []
    for page in pages:
        combined.extend(page)
    return combined


def fetch_products_sync(base_url: str, total_pages: int, page_size: int) -> list[dict[str, Any]]:
    return asyncio.run(fetch_products(base_url, total_pages, page_size))
