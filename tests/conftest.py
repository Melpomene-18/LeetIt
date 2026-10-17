import pytest
from db import models

@pytest.fixture
async def db(tmp_path):
    """Fixture to setup a temp database, hand the connection over, then resolve."""
    conn = await models.init_db(str(tmp_path))
    yield conn
    await conn.close()