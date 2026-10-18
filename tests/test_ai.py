import pytest
from services.ai import generate_tips
from helpers import mock_ai_client

@pytest.mark.asyncio
async def test_generate_tips_normal():
    # Create the mock client.
    mock_client = mock_ai_client('{"tips": ["hint1", "hint2", "hint3"]}')

    # Feed the mock client into our generate_tips function, obtaining the result.
    result = await generate_tips("test", "test", mock_client, "test")

    # Assert that our result should have been handled normally.
    assert result == ["hint1", "hint2", "hint3"]

@pytest.mark.asyncio
async def test_generate_tips_malformed():
    # Create the mock client.
    mock_client = mock_ai_client('{"thin}{"}')

    # Feed the mock client into our generate_tips function, obtaining the result.
    result = await generate_tips("test", "test", mock_client, "test")

    # Assert that, with our malformed response, it should return [].
    assert result == []

@pytest.mark.asyncio
async def test_generate_tips_wrong_tip_count():
    # Create the mock client.
    mock_client = mock_ai_client('{"tips": ["hint1", "hint2", "hint3", "hint4"]}')

    # Feed the mock client into our generate_tips function, obtaining the result.
    result = await generate_tips("test", "test", mock_client, "test")

    # Assert that, with our tips object having more than three tips, it should return [].
    assert result == []

@pytest.mark.asyncio
async def test_generate_tips_not_list():
    # Create the mock client.
    mock_client = mock_ai_client('{"tips": "This is just a string, not a list.}')

    # Feed the mock client into our generate_tips function, obtaining the result.
    result = await generate_tips("test", "test", mock_client, "test")

    # Assert that, with our tips object being translatable, but not to a list, it should return []. 
    assert result == []