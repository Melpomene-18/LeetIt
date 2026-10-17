import pytest
from db import models
from datetime import datetime, timedelta
from conftest import seed_user, seed_problem

@pytest.mark.asyncio
async def test_mark_complete(db):
    # Seeds and gets the id's for a user, and a problem.
    user1_id = await seed_user("snowflake1", "leet1")
    problem1_id = await seed_problem("2026-10-06")

    # Marks the problem as complete.
    result = await models.mark_complete(user1_id, problem1_id)

    # Asserts that the problem is completed.
    assert result is True

@pytest.mark.asyncio
async def test_mark_complete_dedup(db):
    # Seeds and get's the id's for a user, and a problem
    user1_id = await seed_user("snowflake1", "leet1")
    problem1_id = await seed_problem("2026-10-06")

    # Marks a problem as complete, before attempting to complete the same problem, with the same user again.
    await models.mark_complete(user1_id, problem1_id)
    result = await models.mark_complete(user1_id, problem1_id)

    # Asserts that the problem is already completed (False).
    assert result is False

@pytest.mark.asyncio
async def test_leaderboard_order_all_time(db):
    # Seeds two users, storing their id's.
    user1_id = await seed_user("snowflake1", "leet1")
    user2_id = await seed_user("snowflake2", "leet2")

    # Seeds two problems, storing their id's.
    problem1_id = await seed_problem("2026-10-06", slug="challenge1")
    problem2_id = await seed_problem("2026-10-07", slug="challenge2")

    # Marks some number of problems completed by users.
    await models.mark_complete(user1_id, problem1_id)
    await models.mark_complete(user2_id, problem1_id)
    await models.mark_complete(user2_id, problem2_id)

    # Obtains the rows created by the leaderboard (all time).
    rows = await models.leaderboard()

    # Asserts that the dictionary returned is in the correct order (DESC).
    assert [dict(row) for row in rows] == [
        {"leetcode_name": "leet2", "completed": 2},
        {"leetcode_name": "leet1", "completed": 1}
    ]

@pytest.mark.asyncio
async def test_leaderboard_order_7d(db):
    # Seeds two users, storing their id's.
    user1_id = await seed_user("snowflake1", "leet1")
    user2_id = await seed_user("snowflake2", "leet2")

    # Dynamically calculate dates inside the 7-day window
    yesterday_str = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    three_days_ago_str = (datetime.now() - timedelta(days=3)).strftime("%Y-%m-%d")

    # Seeds three problems, storing their id's (one is outside the range, ensuring timeframe works).
    problem1_id = await seed_problem(yesterday_str, slug="challenge1")
    problem2_id = await seed_problem(three_days_ago_str, slug="challenge2")
    problem3_id = await seed_problem("2000-01-01", slug="challenge3")

    # Marks some number of problems as completed by users.
    await models.mark_complete(user1_id, problem1_id)
    await models.mark_complete(user1_id, problem3_id)
    await models.mark_complete(user2_id, problem1_id)
    await models.mark_complete(user2_id, problem2_id)

    # Obtains the rows created by the leaderboard (7 days).
    rows = await models.leaderboard(7)

    # Asserts that the dictionary is both limited by timeframe, and is in the correct order (DESC).
    assert [dict(row) for row in rows] == [
        {"leetcode_name": "leet2", "completed": 2},
        {"leetcode_name": "leet1", "completed": 1}
    ]

@pytest.mark.asyncio
async def test_tips_roundtrip(db):
    # Seed a problem and obtain it's id.
    problem1_id = await seed_problem("2026-10-06")

    # Define an example set of tips.
    tips = ["vague tip", "middle tip", "specific tip"]

    # Save and reobtain the tips.
    await models.save_tips(problem1_id, tips)
    result = await models.get_tips(problem1_id)

    # Asserts that they are the same as what fed them.
    assert result == tips

@pytest.mark.asyncio
async def test_set_leetcode_name_upsert(db):
    # Rather than manually using the seeder, we simply update the users username.
    await models.set_leetcode_name("snowflake1", "first")
    await models.set_leetcode_name("snowflake1", "second")

    # Obtains that user.
    user = await models.get_user_by_discord("snowflake1")

    # Asserts that their new username should match what they updated it to.
    assert user["leetcode_name"] == "second"

@pytest.mark.asyncio
async def test_was_reminded(db):
    # First, mark a theoretical guild1 as reminded, obtaining True.
    await models.mark_reminded("guild1", "2026-10-06")
    result1 = await models.was_reminded("guild1", "2026-10-06")

    # Secondly, don't mark a theoretical guild2 as reminded, obtaining False.
    result2 = await models.was_reminded("guild2", "2026-10-06")

    # Assert that our first guild was reminded (True), but our second guild wasn't (False).
    assert result1 is True
    assert result2 is False