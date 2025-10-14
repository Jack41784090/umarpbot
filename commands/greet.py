import discord
from discord.ext import commands
from discord import app_commands

class Greetings(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self._last_member = None

    @commands.Cog.listener()
    async def on_member_join(self, member):
        channel = member.guild.system_channel
        if channel is not None:
            await channel.send('Welcome {0.mention}.'.format(member))

    @app_commands.command(name='hello', description='Says hello')
    async def hello(self, interaction: discord.Interaction, member: discord.Member | None = None):
        """Says hello"""
        target_member = member or interaction.user
        if self._last_member is None or self._last_member.id != target_member.id:
            await interaction.response.send_message(f'Hello {target_member.name}~')
        else:
            await interaction.response.send_message(f'Hello {target_member.name}... This feels familiar.')
        self._last_member = target_member
        

async def setup(bot):
    await bot.add_cog(Greetings(bot))