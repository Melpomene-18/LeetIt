import aiosqlite
from datetime import datetime, timezone, timedelta

_db: aiosqlite.Connection | None = None

async def init_db(path: str = "leetcode.db") -> aiosqlite.Connection:
    """
    Initializes the database, and creates it assuming it doesn't already exist.

    Parameters:
    path (str): The path and name that your database corresponds to, defaults to 'leetcode.db'.

    Return:
    aiosqlite.Connection: A connection class that corresponds to the database connection.
    """

    # Defines the database globally.
    global _db

    # Connects and modifies subsequent database value access by using keys, rather than index.
    _db = await aiosqlite.connect(path)
    _db.row_factory = aiosqlite.Row

    # Enables foreign keys, and initializes the database based on the schema file.
    await _db.execute("PRAGMA foreign_keys = ON")
    with open("db/schema.sql") as f:
        await _db.executescript(f.read())
    await _db.commit()

    # Returns the active database connection.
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
    """
    Obtains user information from the database based on the provided Discord ID.

    Parameters:
    discord_id (str): A string corresponding to the discord id of the user who made the request.

    Returns:
    Row: Returns a row containing corresponding to the user_id.
    """

    cursor = await _db.execute(
        "SELECT * FROM users WHERE discord_id = ?",
        (discord_id,),
    )
    return await cursor.fetchone()

async def save_daily(date: str, name: str, difficulty: str, slug: str, link: str) -> None:
    """
    Inserts the corresponding problem and it's relevant information to the database.

    Parameters:
    date (str): The date corresponding to when the problem was the daily problem.
    name (str): The name of the problem.
    difficulty (str): The difficulty of the problem.
    slug (str): The title slug that corresponds to the problem.
    link (str): The link to the problem.

    Returns:
    None
    """
    
    await _db.execute(
        """
        INSERT INTO problem (name, difficulty, date, link, slug)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(date) DO UPDATE SET
            name = excluded.name,
            difficulty = excluded.difficulty,
            link = excluded.link,
            slug = excluded.slug
        """,
        (name, difficulty, date, link, slug),
    )
    await _db.commit()

async def get_daily(date: str):
    """
    Fetches the row that corresponds to the date of the daily challenge.

    Parameters:
    date (str): The date of the daily problem one wishes to find.

    Returns:
    Row: Returns the row corresponding to the daily challenge.
    """

    cursor = await _db.execute(
        "SELECT * FROM problem WHERE date = ?",
        (date,),
    )
    return await cursor.fetchone()

async def mark_complete(user_id: int, problem_id: int) -> bool:
    """
    Marks the daily problem as being complete.

    Parameters:
    user_id (int): An id that uniquely identifies the user in the database.
    problem_id (int): An id that uniquely identifies the problem in the database.

    Returns:
    bool: True or False depending on whether or not the challenge is, or was already marked as completed.
    """
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    cursor = await _db.execute(
        """
        INSERT OR IGNORE INTO completion (user_id, problem_id, completed_at)
        VALUES (?, ?, ?)
        """,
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

async def leaderboard(days: int | None = None):
    """
    Returns the sorted Rows of the completions done by users, constrained by a given time.

    Parameters:
    days (int | None): The number of days you want to track when making the leaderboard. None is all time.

    Returns:
    Rows: Rows corresponding to users, ordered by number of completions.
    """

    if days is None:
        cursor = await _db.execute(
            """
            SELECT users.leetcode_name, COUNT(*) AS completed
            FROM completion
            JOIN users ON completion.user_id = users.user_id
            GROUP BY users.user_id
            ORDER BY completed DESC
            LIMIT 10
            """
        )
    else:
        target_date = datetime.now(timezone.utc) - timedelta(days=days)
        cutoff_date = target_date.strftime("%Y-%m-%d")
        cursor = await _db.execute(
            """
            SELECT users.leetcode_name, COUNT(*) AS completed
            FROM completion
            JOIN users ON completion.user_id = users.user_id
            JOIN problem ON completion.problem_id = problem.problem_id
            WHERE problem.date >= ?
            GROUP BY users.user_id
            ORDER BY completed DESC
            LIMIT 10
            """,
            (cutoff_date,),
        )
    return await cursor.fetchall()

async def save_tips(problem_id: int, tips: list[str]) -> None:
    """
    Saves a list of tips to the tips table in the database.

    Parameters:
    problem_id (int): An integer corresponding to the id of the problem.
    tips (list[str]): A list of strings each containing a tip, indexed from 1-3.

    Returns:
    None
    """

    for index, tip in enumerate(tips, start=1):
        await _db.execute(
            """
            INSERT OR IGNORE INTO tips (problem_id, tip_depth, tip_text)
            VALUES (?, ?, ?)
            """,
            (problem_id, index, tip),
        )
    await _db.commit()

async def get_tips(problem_id: int) -> list[str]:
    """
    Gets all tips related to provided problem_id.

    Parameters:
    problem_id (int): The id that corresponds to the problem you seek to find tips from.

    Returns:
    list[str]: The tips associated with a problem, ordered from vaguest to most specific.
    """

    cursor = await _db.execute(
        "SELECT tip_text FROM tips WHERE problem_id = ? ORDER BY tip_depth",
        (problem_id,),
    )
    rows = await cursor.fetchall()
    return [row["tip_text"] for row in rows]

async def get_settings(guild_id: str):
    """
    Retrieves the settings configured for a specified server.

    Parameters:
    guild_id (str): Corresponds to the server id where the request was sent from.

    Returns:
    Either None, or information corresponding to the guild's configured settings.
    """
    
    cursor = await _db.execute(
        "SELECT * FROM guild_settings WHERE guild_id = ?",
        (guild_id,),
    )
    return await cursor.fetchone()

async def save_settings(guild_id: str, channel_id: str, reminder_hour: int) -> None:
    """
    Inserts or updates a guild's reminder configuration, keyed on guild_id.

    Parameters:
    guild_id (str): Corresponds to the server id where the request was sent from.
    channel_id (str): The channel id to send reminders to.
    reminder_hour (int): The hour (0-23, UTC) to fire the daily reminder.

    Returns:
    None
    """

    await _db.execute(
        """
        INSERT INTO guild_settings (guild_id, channel_id, reminder_hour)
        VALUES (?, ?, ?)
        ON CONFLICT(guild_id) DO UPDATE SET
            channel_id = excluded.channel_id,
            reminder_hour = excluded.reminder_hour
        """,
        (guild_id, channel_id, reminder_hour),
    )
    await _db.commit()

async def get_settings_by_hour(reminder_hour: int):
    """
    Retrieves every guild's reminder configuration, used by the scheduler loop.

    Parameters:
    reminder_hour (int): The configured hour set.

    Returns:
    list: A list of rows, one per configured guild that matches the provided hour.
    """

    cursor = await _db.execute(
        "SELECT * FROM guild_settings WHERE reminder_hour = ?",
        (reminder_hour,),
    )
    return await cursor.fetchall()

async def mark_reminded(guild_id: str, date: str) -> None:
    """
    Marks a guild as having been reminded for that day.

    Parameters:
    guild_id (str): The id of the corresponding guild to be reminded.
    date (str): The current date, such that we can track when the server was reminded.

    Returns:
    None
    """
    
    await _db.execute(
        "INSERT OR IGNORE INTO reminder_sent (guild_id, date) VALUES (?, ?)",
        (guild_id, date),
    )
    await _db.commit()

async def was_reminded(guild_id: str, date: str) -> bool:
    """
    Checks whether or not a server was reminded for that day.

    Parameters:
    guild_id (str): The id of the corresponding guild to be checking.
    date (str): The current date, such that we can track when the server was reminded.

    Returns:
    bool: Corresponds to whether or not we already reminded the server.
    """

    cursor = await _db.execute(
        "SELECT 1 FROM reminder_sent WHERE guild_id = ? AND date = ?",
        (guild_id, date),
    )
    return await cursor.fetchone() is not None
