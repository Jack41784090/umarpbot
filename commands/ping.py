from discord.ext import commands
import discord
from typing import Optional


class General(commands.Cog):
    """
    A cog for general-purpose commands.
    """
    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_ready(self):
        """This event is called when the cog is ready."""
        print(f'{self.__class__.__name__} cog has been loaded.')

    @commands.command(name='ping', help='Responds with the bot\'s latency.')
    async def ping(self, ctx):
        """Simple command to check if the bot is responsive."""
        latency = round(self.bot.latency * 1000)  # Latency in milliseconds
        await ctx.send(f'Pong! Latency: {latency}ms')

    @commands.command(name='hello', help='The bot says hello.')
    async def hello(self, ctx, member: Optional[discord.Member] = None):
        """A simple hello command."""
        member = member or ctx.author
        await ctx.send(f'Hello, {member.mention}!!')

# This setup function is required for the cog to be loaded by the bot.
async def setup(bot):
    await bot.add_cog(General(bot))