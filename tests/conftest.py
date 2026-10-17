import pytest_asyncio
from db import models

@pytest_asyncio.fixture
async def db(tmp_path):
    """Fixture to setup a temp database, hand the connection over, then resolve."""
    conn = await models.init_db(str(tmp_path / "test.db"))
    yield conn
    await conn.close()

async def seed_user(discord_id: str, leetcode_name: str) -> int:
    """Create a user and return their database user_id"""
    await models.set_leetcode_name(discord_id, leetcode_name)
    user = await models.get_user_by_discord(discord_id)
    return user["user_id"]

async def seed_problem(date: str, name="Challenge", difficulty="Easy", slug="problem-slug", link="https://leetcode.com/problems/") -> int:
    """Create a problem and return its problem_id"""
    await models.save_daily(date, name, difficulty, slug, link)
    daily = await models.get_daily(date)
    return daily["problem_id"]