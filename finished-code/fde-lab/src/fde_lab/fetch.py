import asyncio
import sys
import time

import httpx


async def fetch_one(client: httpx.AsyncClient, gate: asyncio.Semaphore, item: int) -> int:
    async with gate:
        for attempt in range(3):
            try:
                reply = await client.get(f"/price/{item}", timeout=2)
                reply.raise_for_status()
                return int(reply.json()["price"])
            except httpx.HTTPError:
                if attempt == 2:
                    raise
                await asyncio.sleep(0.2 * 2**attempt)
    raise RuntimeError("unreachable")


async def fetch_all(base: str, count: int, limit: int) -> list[int]:
    gate = asyncio.Semaphore(limit)
    async with httpx.AsyncClient(base_url=base) as client:
        return await asyncio.gather(*(fetch_one(client, gate, i) for i in range(count)))


if __name__ == "__main__":
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    began = time.perf_counter()
    prices = asyncio.run(fetch_all("http://127.0.0.1:8001", 50, limit))
    print(f"limit {limit}: {len(prices)} prices in {time.perf_counter() - began:.1f}s")
