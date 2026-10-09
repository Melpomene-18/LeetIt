PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    discord_id TEXT UNIQUE NOT NULL,
    leetcode_name TEXT
);

CREATE TABLE IF NOT EXISTS problem (
    problem_id INTEGER PRIMARY KEY AUTOINCREMENT,
    problem_name TEXT NOT NULL,
    problem_difficulty TEXT NOT NULL,
    problem_date TEXT NOT NULL UNIQUE,
    leetcode_link TEXT NOT NULL,
    problem_slug TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS tips (
    tips_id INTEGER PRIMARY KEY AUTOINCREMENT,
    problem_id INTEGER NOT NULL,
    tip_depth INTEGER CHECK (tip_depth BETWEEN 1 AND 3),
    tip_text TEXT NOT NULL,

    FOREIGN KEY (problem_id) REFERENCES problem (problem_id)
);

CREATE TABLE IF NOT EXISTS completion (
    user_id INTEGER NOT NULL,
    problem_id INTEGER NOT NULL,
    completed_at TEXT NOT NULL,

    FOREIGN KEY (user_id) REFERENCES users (user_id),
    FOREIGN KEY (problem_id) REFERENCES problem (problem_id),
    PRIMARY KEY (user_id, problem_id)
);