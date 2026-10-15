import discord
from discord import app_commands
from discord.ext import commands
from db import models
from services import leetcode
from services import ai
from cogs import daily_cog

def build_tips_embed(tips: list[str], revealed: int, title: str) -> discord.Embed:
    """
    Builds the embed for the LeetCode problem tips.

    Parameters:
    tips (list[str]): A list containing strings that represent each tip.
    revealed (int): How many tips as of now that have been revealed (starts at 1).
    title (str): A string that corresponds to the title of the problem.

    Returns:
    discord.Embed: The built embed for the tips.
    """

    lines = []
    revealed_tips = tips[:revealed]
    for index, tip in enumerate(revealed_tips, start=1):
        lines.append(f"**Hint {index}:** {tip}")
    
    embed = discord.Embed(
        title=title,
        description="\n\n".join(lines)
    )
    return embed

class TipsView(discord.ui.View):
    def __init__(self, tips, title):
        super().__init__(timeout=180)
        self.tips = tips
        self.title = title
        self.index = 1

    @discord.ui.button(label="Next hint", style=discord.ButtonStyle.primary)
    async def next_hint(self, interaction, button):
        """Gets the next hint for today's LeetCode problem."""
        await interaction.response.defer()
        self.index += 1
        embed = build_tips_embed(self.tips, self.index, self.title)
        if self.index >= 3:
            self.clear_items()
        await interaction.edit_original_response(embed=embed, view=self)

class TipsCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="tips", description="Get hints for today's LeetCode problem")
    async def tips(self, interaction: discord.Interaction):
        """Gets or generates tips for todays daily LeetCode problem."""
        await interaction.response.defer(ephemeral=True)

        # Gather and resolve, and possibly save information about the daily problem, and gather problem_id.
        daily = await daily_cog.fetch_and_store_daily()
        problem_row = await models.get_daily(daily["date"])
        problem_id = problem_row["problem_id"]

        # Get tips.
        tips = await models.get_tips(problem_id)
        if not tips:
            # Tips has yet to be called, must generate.
            desc = await leetcode.generate_problem_description(daily["slug"])
            tips = await ai.generate_tips(daily["title"], desc["content"])
            if not tips:
                # Something went wrong, resolve gracefully.
                await interaction.followup.send("Tips unavailable right now.")
                return
            await models.save_tips(problem_id, tips)

        view = TipsView(tips, daily["title"])
        embed = build_tips_embed(tips, revealed=1, title=daily["title"])
        await interaction.followup.send(embed=embed, view=view, ephemeral=True)

async def setup(bot):
    await bot.add_cog(TipsCog(bot))
