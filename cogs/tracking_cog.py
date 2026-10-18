import discord
from discord import app_commands
from discord.ext import commands
from db import models
from datetime import datetime, timezone

class TrackingCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="link", description="Link your LeetCode account")
    async def link(self, interaction: discord.Interaction, leetcode_username: str):
        """Links the provided username to the user_id, setting it in the database."""
        discord_id_str = str(interaction.user.id)

        # Sets the username in the database, before informing the user.
        await models.set_leetcode_name(discord_id_str, leetcode_username)
        await interaction.response.send_message(f"Linked as {leetcode_username}!")

    @app_commands.command(name="mark", description="Mark a daily LeetCode problem as complete")
    async def mark(self, interaction: discord.Interaction):
        """Marks a daily challenge as being complete."""
        discord_id_str = str(interaction.user.id)
        today_str = datetime.now(timezone.utc).strftime('%Y-%m-%d')

        # Grabs and checks if the account is linked in the first place.
        user_row = await models.get_user_by_discord(discord_id_str)
        if user_row is None:
            await interaction.response.send_message("Please ensure your account is linked first.")
            return

        # Grabs the problem, and checks if the daily problem has been saved.
        problem_row = await models.get_daily(today_str)
        if problem_row is None:
            await interaction.response.send_message("No daily problem saved yet (use /daily, or wait for the scheduler if active).")
            return

        # Marks the problem as being completed or not, based on the value stored in result.
        result = await models.mark_complete(user_row["user_id"], problem_row["problem_id"])
        if result:
            await interaction.response.send_message("Daily LeetCode problem marked as completed. Congratulations!")
        else:
            await interaction.response.send_message("You have already marked this challenge as complete.")

async def setup(bot):
    await bot.add_cog(TrackingCog(bot))