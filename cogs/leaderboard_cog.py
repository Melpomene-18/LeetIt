import discord
from discord import app_commands
from discord.ext import commands
from db import models

# Ranges for the leaderboard.
RANGES = {
    "lb_all": ("All Time", None),
    "lb_7d": ("Last 7 Days", 7),
    "lb_30d": ("Last 30 Days", 30)
}

def build_leaderboard_embed(rows, title: str) -> discord.Embed:
    """
    Creates the leaderboard embed.

    Parameters:
    rows: Rows that correspond to the filtered data from the database.
    title (str): String corresponding to the title of the leaderboard.

    Returns:
    discord.Embed: The constructed embed representing the leaderboard. 
    """

    # Build each row , appending it to lines.
    lines = []
    for rank, row in enumerate(rows, start=1):
        name = row["leetcode_name"] or "unknown"
        lines.append(f"**{rank}** {name} - {row['completed']} solved")

    # For each element, join on a newline, otherwise return a string of no completions.
    value = "\n".join(lines) if lines else "No completions yet."

    embed = discord.Embed(
        title=title,
        color=discord.Color.blue()
    )
    embed.add_field(name="Leaderboard", value=value, inline=False)

    return embed

class LeaderboardView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=180)

    async def show_range(self, interaction, custom_id):
        """Shows the leaderboard in its range, based on the provided custom_id."""
        await interaction.response.defer()
        title, days = RANGES[custom_id]
        rows = await models.leaderboard(days)
        embed = build_leaderboard_embed(rows, title)
        await interaction.edit_original_response(embed=embed)

    @discord.ui.button(label="All Time", custom_id="lb_all")
    async def all_time(self, interaction, button):
        await self.show_range(interaction, "lb_all")

    @discord.ui.button(label="7 Days", custom_id="lb_7d")
    async def seven_days(self, interaction, button):
        await self.show_range(interaction, "lb_7d")

    @discord.ui.button(label="30 Days", custom_id="lb_30d")
    async def thirty_days(self, interaction, button):
        await self.show_range(interaction, "lb_30d")

class LeaderboardCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="leaderboard", description="Displays the all time leaderboard")
    async def leaderboard(self, interaction: discord.Interaction):
        """Displays the leaderboard, defaulting to displaying by All Time."""
        rows = await models.leaderboard(None)
        embed = build_leaderboard_embed(rows, "All Time")
        await interaction.response.send_message(embed=embed, view=LeaderboardView())

async def setup(bot):
    await bot.add_cog(LeaderboardCog(bot))
