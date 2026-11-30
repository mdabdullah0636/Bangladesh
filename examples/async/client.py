import asyncio

from bangladesh_sdk import AsyncBangladesh


async def main() -> None:
    async with AsyncBangladesh(base_url="https://api.example.invalid") as bd:
        print(await bd.get("/v1/country"))


if __name__ == "__main__":
    asyncio.run(main())
