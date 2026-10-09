import discord
from discord.ext import commands
from discord import app_commands
import os
from dotenv import load_dotenv

from db import models

load_dotenv()

class MyBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        await models.init_db()
        await self.tree.sync()  # push slash commands to Discord

bot = MyBot()

@bot.tree.command(name="ping", description="pong!")
async def hello(interaction: discord.Interaction):
    await interaction.response.send_message("Ping Pong!")

bot.run(os.getenv("DISCORD_TOKEN"))