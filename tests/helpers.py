from db import models
from unittest.mock import AsyncMock, MagicMock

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

def mock_ai_client(content: str) -> MagicMock:
    """Mock the openai client, preconfigured to return defined responses."""
    # Mock the choice of the client, representing the generated content.
    mock_choice = MagicMock()
    mock_choice.message.content = content

    # Mock the response, representing a list of choices.
    mock_response = MagicMock()
    mock_response.choices = [mock_choice]

    # Mock the create function, returning our mock response.
    mock_create = AsyncMock(return_value=mock_response)

    # Mock the client, using our mock_create as a method.
    mock_client = MagicMock()
    mock_client.chat.completions.create = mock_create

    # Return our mock client.
    return mock_client