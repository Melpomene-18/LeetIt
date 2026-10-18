# LeetIt
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

LeetIt is a daily reminder bot for Discord that implements an honour based completion system,
leaderboard, and serves the users with AI-generated hints.

## Features
- Users can fetch the daily LeetCode problem, structured as an easily accessible embed.
- Rather than fetching manually, a daily reminder can be set, controlling where, and when the daily problem is displayed. Measured in UTC time.
- Compete with other members using our built-in leaderboard, which measures by completions, and can be filtered by all-time, the last 7 days, or the last 30 days.
- Need extra hints? LeetIt, using a compatible openai API can generate up to three hints, serving them in decreasing ambiguity without outright revealing the answer.

## Architecture
LeetIt was designed in a way that separates our concerns into three layers. At the lowest level we have db/, which serves as our single source of truth, maintaining SQLites persistence. In the middle would be services/, which houses our external systems, built for accessing the LeetCode GraphQL API, and making requests to your LLM of choice. At the top layer are cogs/, which in essence are the driving force between serving everything to the user in the form of Discord commands. Consequently, the cogs never handle HTTP requests or SQL commands directly, and neither of the other two services import Discord, making them easily swappable.

## Tech Stack
- Python 3.13+
- discord.py
- aiosqlite
- httpx
- openai
- pytest

## Basic Setup
1. Before anything else, ensure that you have a valid Discord Token, as well as an OpenAI compatible API key, as they are required.
2. Pull the project using `git clone https://github.com/Melpomene-18/LeetIt.git`, before installing the required dependencies using `pip install -r requirements.txt`.
3. Invite your Discord bot to the desired server, ensuring that for OAuth2 scopes you have checked: bot + application.commands.
4. Use `cp .env.example .env`, and fill in the environment values. Avoid wrapping variables in quotes, especially if you intend at some point to use the Docker setup instead, as this will mess up .env parsing.
5. Run the program using `python main.py`.

## Docker Setup (Recommended)
1. Before anything else, ensure that you have a valid Discord Token, as well as an OpenAI compatible API key, as they are required.
2. Pull the project using `git clone https://github.com/Melpomene-18/LeetIt.git`.
3. Use `cp .env.example .env`, and fill in the environment values. Avoid wrapping variables in quotes, as this will mess up Dockers .env parsing.
4. In the directory where the Dockerfile is contained, build it using `docker build -t leetit .`.
5. Now run it using `docker run -d --env-file .env -v ./data:/app/data leetit` (Note: This persists our logging and database into the ./data host folder by default). This also serves as a clean to compromise to remain idiomatic with Discord.py's logging, as Docker only reads through stderr and stdout, as opposed to our discord.log file.  

## Configuration
| Variable | Purpose | Example |
| :--- | :--- | :--- |
| DISCORD_TOKEN | The bot token from the Discord Developer Portal | MTE... |
| OPENAI_API_KEY | Your LLM provider key | sk-... |
| OPENAI_BASE_URL | Any OpenAI-compatible base URL | https://api.deepseek.com/v1 (example) |
| AI_MODEL | Model string your provider exposes | deepseek-v4-pro (example) |

## Commands
| Command | What it does |
| :--- | :--- |
| /link leetcode_username | Links your account |
| /mark | Mark today's daily LeetCode problem as complete |
| /daily | Show today's daily LeetCode problem |
| /set_reminder channel hour | Configures the daily reminder |
| /leaderboard | Completion leaderboard with time-range buttons |
| /tips | Ephemeral tips, shown one at the time |

## Design Decisions
**Dates and times are stored as UTC strings**: LeetCode resets their daily challenge following UTC-midnight. We store either a `YYYY-MM-DD` date or a full ISO-8601 timestamp, both of which sort chronologically as strings, since SQLite has no datetime type.

**Discord snowflakes are stored as text**: Common practice, done so because it exceeds JavaScripts safe-integer range. Thus we use str() on write, only using int() when the Discord API needs it.

**We track completion by an existing row**: By following an `INSERT OR IGNORE` format with a composite key (user_id, problem_id), we prevent duplicate completions from a user, using the existence of the row itself as proof the problem was completed.

**For leaderboard tracking we filter on problem.date**: Rather than filtering on completed_at, we filter on problem.date so that "the last 7 days" means completions for the 7 most recent daily problems, as opposed to all the problems completed within that timeframe (keeping in mind that we are working around UTC time).

**Sending reminders, then marking them**: If it were the other way around and the send fails, it would have marked the reminder as having been sent. In our implementation the worst case means it just sends a duplicate reminder.

**Tips are generated once, before being cached in SQLite**: To prevent unnecessary API calls (which may be costly), tips are only generated once per problem, on demand, by users. Otherwise it sends the cached response. 

**Tips are managed per user, with the tips reveal state living in the tip ephemeral view**: Rather than persisting individual tip reveal, it is simply tracked per user by state held within the embed view.

**Tips are AI-generated with a strict JSON output**: Given the volatile nature of relying on an AI to oblige wholly, we ensure that it must respond with a JSON friendly response structured as `{"tips": [...]}`. Failure to do so returns empty, and we have it degrade gracefully.

**We fetch description on demand as opposed to persisting it**: None of the other features require content (read: description) to be persisted, and on its own content is an HTML blob that must be parsed.

## Known Limitations
- Because LeetCode uses an undocumented GraphQL endpoint and is Cloudflare protected, the bot may be prone to 403 errors, or stop working without warning.
- Uses an honour based system since the LeetCode API only displays the latest 20 completions, hence why we forego verification entirely.
- Defaults to a UTC-hour based timezone to align with LeetCode, which as of now cannot be modified.
- Current Regex implementation strips certain important tags from the problem description, such as things like: \<sup>/\<sub> (superscripts and subscripts).

## License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
