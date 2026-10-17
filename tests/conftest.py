import pytest
import pytest_asyncio
from db import models

@pytest_asyncio.fixture
async def db(tmp_path):
    """Fixture to setup a temp database, hand the connection over, then resolve."""
    conn = await models.init_db(str(tmp_path / "test.db"))
    yield conn
    await conn.close()