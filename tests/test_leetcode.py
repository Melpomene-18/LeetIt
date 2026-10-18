import pytest
from services.leetcode import clean_content, get_daily_problem
import httpx

def test_clean_content_strips_html():
    """Tests to see whether or not clean_content can properly clean HTML tags."""
    assert clean_content("<p>The <b>Elephant</b> is not red.</p>") == "The Elephant is not red."

def test_clean_content_collapses_whitespace():
    """Tests to see whether or not line breaks or extra whitespace is properly trimmed."""
    assert clean_content("\n\n      AIRTIME    \n\n") == "AIRTIME"

def test_clean_content_unescapes_entities():
    """Tests to see whether or not HTML entities correctly parse into their corresponding character."""
    assert clean_content("&lt;hmm&gt;") == "<hmm>"

def test_clean_content_handles_empty():
    """Tests to see whether or not empty content properly returns empty content."""
    assert clean_content("") == ""

@pytest.mark.asyncio
async def test_get_daily_problem(monkeypatch):
    """Tests to see whether or not the get_daily_problem function returns the correct format."""

    # Builds the graphQL payload.
    inner = {
        "date": "2026-10-06",
        "link": "/problems/two-sum/daily",
        "question": {
            "title": "Two Sum",
            "titleSlug": "two-sum",
            "difficulty": "Easy",
        },
    }
    
    payload = {
        "data": {
            "activeDailyCodingChallengeQuestion": inner
        }
    }

    # Creates a fake post.
    async def fake_post(self, *args, **kwargs):
        return httpx.Response(
            status_code=200,
            json=payload,
            request=httpx.Request("POST", "https://leetcode.com/graphql"),
        )

    # Sets the fake_post as the "post" method for the duration of the test.
    monkeypatch.setattr(httpx.AsyncClient, "post", fake_post)

    # Stores the result of our call to get_daily_problem (now using fake_post).
    result = await get_daily_problem()

    # Asserts that it will return a proper format.
    assert result == {
        "date": "2026-10-06",
        "link": "https://leetcode.com/problems/two-sum/daily",
        "title": "Two Sum",
        "slug": "two-sum",
        "difficulty": "Easy",
    }