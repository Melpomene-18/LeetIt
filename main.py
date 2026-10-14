import discord
from discord.ext import commands
from discord import app_commands
import os
from dotenv import load_dotenv
from db import models

# Load .env variables.
load_dotenv()

class MyBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        await models.init_db()
        await self.load_extension("cogs.daily_cog")
        await self.load_extension("cogs.tracking_cog")
        await self.load_extension("cogs.leaderboard_cog")
        await self.load_extension("cogs.tips_cog")
        await self.tree.sync()  # Push slash commands to Discord.

bot = MyBot()

bot.run(os.getenv("DISCORD_TOKEN"))
