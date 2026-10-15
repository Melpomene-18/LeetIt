import logging
import os
import discord
from discord.ext import commands
from dotenv import load_dotenv 
from db import models

# Load .env variables.
load_dotenv()

class MyBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(command_prefix=None, intents=intents)

    async def setup_hook(self):
        await models.init_db()
        await self.load_extension("cogs.daily_cog")
        await self.load_extension("cogs.tracking_cog")
        await self.load_extension("cogs.leaderboard_cog")
        await self.load_extension("cogs.tips_cog")
        await self.tree.sync()  # Push slash commands to Discord.

bot = MyBot()

# Set up the discord logging, before starting the bot.
handler = logging.FileHandler(filename="data/discord.log", encoding="utf-8", mode="a")
bot.run(os.getenv("DISCORD_TOKEN"), log_handler=handler)
