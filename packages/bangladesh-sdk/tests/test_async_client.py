from pathlib import Path

from bangladesh_sdk import AsyncBangladesh


async def test_async_offline_resources_use_external_data_dir(sdk_data_dir: Path):
    async with AsyncBangladesh(data_dir=sdk_data_dir) as client:
        country = await client.country.get()
        divisions = await client.geo.divisions()
        records = await client.data.records("bd.geography.divisions")
        results = await client.search.search("Dhaka")

    assert country.name == "বাংলাদেশ"
    assert divisions[0]["id"] == "BD-ADM-DIV-DHA"
    assert records == divisions
    assert results == divisions
