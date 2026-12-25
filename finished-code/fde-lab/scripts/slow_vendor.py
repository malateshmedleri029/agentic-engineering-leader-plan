import asyncio

from fastapi import FastAPI

app = FastAPI()


@app.get("/price/{item}")
async def price(item: int) -> dict[str, int]:
    await asyncio.sleep(0.5)
    return {"item": item, "price": item * 10}
