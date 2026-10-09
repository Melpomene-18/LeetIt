import discord
from discord import app_commands
from discord.ext import commands
from db import models

class TrackingCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="link", description="Link your LeetCode account")
    async def link(self, interaction: discord.Interaction, leetcode_username: str):
        await models.set_leetcode_name(str(interaction.user.id), leetcode_username)
        await interaction.response.send_message(f"Linked as {leetcode_username}!")

async def setup(bot):
    await bot.add_cog(TrackingCog(bot))