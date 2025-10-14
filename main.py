import asyncio
import os
import pathlib
from time import time
import discord
from discord.ext import commands
import config

intents = discord.Intents.default()
intents.message_content = True



class UmaBot(commands.Bot):
    
    _watcher: asyncio.Task

    def __init__(self, ext_dir: str, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.ext_dir = pathlib.Path(ext_dir)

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
    
    # async def setup_hook(self):
    #     for filename in os.listdir('./commands'):
    #         if filename.endswith('.py'):
    #             try:
    #                 await bot.load_extension(f'commands.{filename[:-3]}')
    #                 print(f'Loaded extension: {filename}')
    #             except Exception as e:
    #                 print(f'Failed to load extension {filename}: {e}')
    #     pass

bot = UmaBot(intents=intents, command_prefix='$', ext_dir='./commands')


# for filename in os.listdir('./commands'):
#     if filename.endswith('.py'):
#         try:
#             bot.load_extension(f'commands.{filename[:-3]}')
#             print(f'Loaded extension: {filename}')
#         except Exception as e:
#             print(f'Failed to load extension {filename}: {e}')

@bot.event
async def on_ready():
    print('We have logged in as {0.user}'.format(bot))

        
if __name__ == "__main__":
    assert config.DISCORD_TOKEN is not None, "DISCORD_TOKEN is not set in the environment variables."
    # bot.load_extension('commands.ping.py')
    bot.run(config.DISCORD_TOKEN)
