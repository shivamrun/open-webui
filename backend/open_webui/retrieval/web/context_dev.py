from __future__ import annotations

import asyncio

import aiohttp
from open_webui.retrieval.web.main import SearchResult, get_filtered_results
from open_webui.utils.session_pool import get_session


async def search_context_dev(
    api_key: str,
    query: str,
    count: int,
    filter_list: list[str] | None = None,
) -> list[SearchResult]:
    """Search the web using Context.dev."""

    if not api_key.strip():
        raise ValueError('Context.dev API key is required')

    if count <= 0:
        return []

    url = 'https://api.context.dev/v1/search'

    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json',
    }

    payload = {
        'query': query[:500],
        'limit': min(count, 100),
        'index': {'id': 'web'},
    }

    session = await get_session()

    try:
        async with session.post(
            url,
            headers=headers,
            json=payload,
            timeout=aiohttp.ClientTimeout(total=30),
        ) as response:
            response.raise_for_status()
            data = await response.json()
    except asyncio.TimeoutError:
        raise RuntimeError('Context.dev search timed out') from None
    except aiohttp.ClientResponseError as e:
        raise RuntimeError(f'Context.dev search failed (HTTP {e.status})') from None
    except (aiohttp.ClientError, ValueError):
        raise RuntimeError('Context.dev search request failed') from None

    results = data.get('results', [])

    if filter_list:
        results = get_filtered_results(results, filter_list)

    return [
        SearchResult(
            link=result['url'],
            title=result.get('title'),
            snippet=result.get('description'),
        )
        for result in results[:count]
        if result.get('url')
    ]
