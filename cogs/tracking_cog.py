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
        discord_id_str = str(interaction.user.id)
        
        await models.set_leetcode_name(discord_id_str, leetcode_username)
        await interaction.response.send_message(f"Linked as {leetcode_username}!")

    @app_commands.command(name="mark", description="Mark a daily LeetCode problem as complete")
    async def mark(self, interaction: discord.Interaction):
        discord_id_str = str(interaction.user.id)
        today_str = datetime.now(timezone.utc).strftime('%Y-%m-%d')

        user_row = await models.get_user_by_discord(discord_id_str)
        if user_row is None:
            await interaction.response.send_message("Please ensure your account is linked first.")
            return


        problem_row = await models.get_daily(today_str)
        if problem_row is None:
            await interaction.response.send_message("No daily problem saved yet.")
            return

        result = await models.mark_complete(user_row["user_id"], problem_row["problem_id"])
        if result:
            await interaction.response.send_message("Daily LeetCode problem marked as completed. Congratulations!")
        else:
            await interaction.response.send_message("You have already marked this challenge as complete.")

async def setup(bot):
    await bot.add_cog(TrackingCog(bot))