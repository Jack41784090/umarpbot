import os
from dotenv import load_dotenv

found_dotenv = load_dotenv()
DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
TEST_GUILD_ID = os.getenv('TEST_GUILD_ID')
BOT_PREFIX = "!"
