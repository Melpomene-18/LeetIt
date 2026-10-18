import logging
import discord
from discord import app_commands
from discord.ext import commands, tasks
from db import models
from services import leetcode
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

# A dictionary with key value pairs corresponding to a color based on its corresponding difficulty.
DIFFICULTY_COLORS = {
    "Easy": discord.Color.green(),
    "Medium": discord.Color.yellow(),
    "Hard": discord.Color.red(),
}

async def fetch_and_store_daily() -> dict:
    """
    Fetches the daily LeetCode, saving it, before returning it.

    Parameters:
    None

    Returns:
    dict: Dictionary corresponding to information about the daily LeetCode problem.
    """

    problem = await leetcode.get_daily_problem()
    await models.save_daily(
        problem["date"],
        problem["title"],
        problem["difficulty"],
        problem["slug"],
        problem["link"],
    )
    return problem


def build_daily_embed(problem: dict) -> discord.Embed:
    """
    Builds the embed for the daily LeetCode problem.

    Parameters:
    problem (dict): The dictionary corresponding to the relevant LeetCode problem.

    Returns:
    discord.Embed: The Resultant embed built using information provided from the daily LeetCode Problem.
    """

    color = DIFFICULTY_COLORS.get(problem["difficulty"], discord.Color.blue())

    embed = discord.Embed(
        title=problem["title"],
        url=problem["link"],
        description="Today's LeetCode daily problem",
        color=color,
        timestamp=datetime.now(timezone.utc),
    )

    embed.add_field(name="Difficulty", value=problem["difficulty"], inline=True)
    embed.add_field(name="Date", value=problem["date"], inline=True)
    embed.add_field(name="Slug", value=f"`{problem['slug']}`", inline=True)

    return embed

class DailyCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    def cog_load(self):
        self.reminder_loop.start()

    @tasks.loop(minutes=1)
    async def reminder_loop(self):
        """Reminder loop to ensure that servers not yet notified have their users thusly reminded."""
        # We try/except the entire loop since there is the possibility that the LeetCode, and the like is unavailable.
        try:
            now = datetime.now(timezone.utc)
            today = now.strftime('%Y-%m-%d')

            # Using now we isolate the hour, obtaining the scheduled users, before filtering them based on whether or not they have already been reminded.
            scheduled_users = await models.get_settings_by_hour(now.hour)
            filtered_users = [user for user in scheduled_users if not await models.was_reminded(user["guild_id"], today)]

            # In the case that everyone has already been reminded, return.
            if not filtered_users:
                return

            # Fetch and create the embed.
            problem = await fetch_and_store_daily()
            embed = build_daily_embed(problem)

            # For every user that's remaining in the filtered users, resolve the channel before sending the embed and marking as reminded.
            for user in filtered_users:
                channel = self.bot.get_channel(int(user["channel_id"]))
                if channel is None:
                    continue # TODO: Implement a more elegant solution.
                
                try:
                    await channel.send(embed=embed)
                    await models.mark_reminded(user["guild_id"], today)
                except (discord.Forbidden, discord.HTTPException) as e:
                    logger.warning("Reminder send failed for guild %s: %s", user["guild_id"], e)
                    continue
        except Exception:
            logger.exception("Reminder loop iteration failed.")

    @reminder_loop.before_loop
    async def before_reminder_loop(self):
        await self.bot.wait_until_ready()

    @app_commands.command(name="daily", description="Fetches the daily LeetCode problem")
    async def daily(self, interaction: discord.Interaction):
        """Fetches the daily problem."""
        await interaction.response.defer()

        # In the case that the LeetCode servers are down, provide a followup.
        try:
            problem = await fetch_and_store_daily()
        except:
            logger.exception("Daily command failed.")
            await interaction.followup.send("Couldn't reach LeetCode right now.", ephemeral=True)
            return
        
        embed = build_daily_embed(problem)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="set_reminder", description="Configure the daily reminder")
    @app_commands.guild_only()
    @app_commands.default_permissions(manage_guild=True)
    async def set_reminder(self, interaction: discord.Interaction, channel: discord.TextChannel, hour: app_commands.Range[int, 0, 23] = 9):
        """Sets the reminder to a designated channel, and at a specified time optionally."""
        await models.save_settings(
            str(interaction.guild.id),
            str(channel.id),
            hour,
        )
        await interaction.response.send_message(f"Reminders will be sent to {channel.mention} at {hour:02d}:00 UTC daily.")

async def setup(bot):
    await bot.add_cog(DailyCog(bot))
