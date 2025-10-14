import asyncio
import os
import pathlib
from time import time
import discord
from discord.ext import commands
import config

intents = discord.Intents.default()
intents.message_content = True

async def sync_commands(ctx: commands.Context | None = None):
    """Sync slash commands to the test guild."""
    print("Syncing commands...")
    try:
        assert config.TEST_GUILD_ID is not None, "TEST_GUILD_ID is not set in the environment variables."
        guild = discord.Object(id=config.TEST_GUILD_ID)
        bot.tree.copy_global_to(guild=guild)
        await bot.tree.sync(guild=guild)
        
        if ctx:
            await ctx.send(f"Commands synced to guild `{config.TEST_GUILD_ID}`.")
        # else:
        print(f"Commands synced to guild {config.TEST_GUILD_ID}.")
    except Exception as e:
        if ctx:
            await ctx.send(f"Error syncing commands: {e}")
        # else:
        print(f"Error syncing commands: {e}")

class UmaBot(commands.Bot):
    
    _watcher: asyncio.Task

    def __init__(self, ext_dir: str, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.ext_dir = pathlib.Path(ext_dir)

    async def on_ready(self):
        print('We have logged in as {0.user}'.format(self))

    async def _load_extensions(self):
        print("Loading extensions...")
        for file in self.ext_dir.rglob("*.py"):
            if file.stem.startswith("_"):
                continue
            try:
                await self.load_extension(".".join(file.with_suffix("").parts))
                print(f"Loaded {file}")
            except commands.ExtensionError as e:
                print(f"Failed to load {file}: {e}")
        await sync_commands()

    async def setup_hook(self):
        await self._load_extensions()
        self._watcher = self.loop.create_task(self._cog_watcher())

    async def _cog_watcher(self):
        print("Watching for changes...")
        last = time()
        while True:
            extensions: set[str] = set()
            for name, module in self.extensions.items():
                if module.__file__ and os.stat(module.__file__).st_mtime > last:
                    extensions.add(name)
            for ext in extensions:
                try:
                    await self.reload_extension(ext)
                    print(f"Reloaded {ext}")
                except commands.ExtensionError as e:
                    print(f"Failed to reload {ext}: {e}")
            last = time()
            await asyncio.sleep(1)

bot = UmaBot(intents=intents, command_prefix=config.BOT_PREFIX, ext_dir='./commands')

@bot.command()
@commands.is_owner() # Restricts this command to the bot owner
async def sync(ctx: commands.Context):
    """Syncs slash commands to the test guild."""
    await sync_commands(ctx)

if __name__ == "__main__":
    assert config.DISCORD_TOKEN is not None, "DISCORD_TOKEN is not set in the environment variables."
    bot.run(config.DISCORD_TOKEN)
