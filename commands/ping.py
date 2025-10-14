from discord.ext import commands
from discord import app_commands
import discord
from typing import Optional


class General(commands.Cog):
    """
    A cog for general-purpose commands.
    """
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name='ping', description='Responds with the bot\'s latency.')
    async def ping(self, interaction: discord.Interaction):
        latency = round(self.bot.latency * 1000) 
        await interaction.response.send_message(f'Pong! Latency: {latency}ms')

async def setup(bot):
    await bot.add_cog(General(bot))