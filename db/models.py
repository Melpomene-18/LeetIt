import aiosqlite
from datetime import datetime, timezone

_db: aiosqlite.Connection | None = None

async def init_db(path: str = "leetcode.db") -> aiosqlite.Connection:
    """
        Initializes the database, and creates it assuming it doesn't already exist.

        Parameters:
        path (str): The path and name that your database corresponds to, defaults to 'leetcode.db'.

        Return:
        aiosqlite.Connection: A connection class that corresponds to the database connection.
    """
    
    global _db
    _db = await aiosqlite.connect(path)

    _db.row_factory = aiosqlite.Row
    await _db.execute("PRAGMA foreign_keys = ON")

    with open("db/schema.sql") as f:
        await _db.executescript(f.read())
    await _db.commit()

    return _db

async def set_leetcode_name(discord_id: str, leetcode_name: str) -> None:
    """
        Inserts or sets the LeetCode username and it's corresponding discord_id,
        based on whether or not it already exists.

        Parameters:
        discord_id (str): A string corresponding to the discord id of the user who made the request.
        leetcode_name (str): A string corresponding to the provided LeetCode username.

        Returns:
        None
    """
    
    await _db.execute(
        """
        INSERT INTO users (discord_id, leetcode_name)
        VALUES (?, ?)
        ON CONFLICT(discord_id) DO UPDATE SET leetcode_name = excluded.leetcode_name
        """,
        (discord_id, leetcode_name),
    )
    await _db.commit()


async def get_user_by_discord(discord_id: str):
    cursor = await _db.execute(
        "SELECT * FROM users WHERE discord_id = ?",
        (discord_id,),
    )
    return await cursor.fetchone()


# TODO: Implement save_daily (don't know Response keys yet).
async def save_daily(problem: dict) -> None:
    raise NotImplementedError


async def get_daily(date: str):
    cursor = await _db.execute(
        "SELECT * FROM problem WHERE date = ?",
        (date,),
    )
    return await cursor.fetchone()


async def mark_complete(user_id: int, problem_id: int) -> bool:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    cursor = await _db.execute(
        "INSERT OR IGNORE INTO completion (user_id, problem_id, completed_at) "
        "VALUES (?, ?, ?)",
        (user_id, problem_id, now),
    )
    await _db.commit()
    return cursor.rowcount == 1


async def is_complete(user_id: int, problem_id: int) -> bool:
    cursor = await _db.execute(
        "SELECT 1 FROM completion WHERE user_id = ? AND problem_id = ?",
        (user_id, problem_id),
    )
    return await cursor.fetchone() is not None

# TODO: Implement leaderboard (wait till everything else is functional).
async def leaderboard(days: int) -> None:
    raise NotImplementedError

# TODO: Implement save_tips (unknown object body, requires AI implementation first).
async def save_tips(problem_id: int, tips) -> None:
    raise NotImplementedError

# TODO: Implement get_tips (similar case).
async def get_tips(problem_id) -> None:
    raise NotImplementedError